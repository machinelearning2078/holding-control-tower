"""Pruebas de integridad del dataset y de las fórmulas del diccionario."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

APP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP))

import data_mock as dm  # noqa: E402
import validators as vm  # noqa: E402


class TestPadron(unittest.TestCase):
    def test_36_unidades_y_capas(self):
        self.assertEqual(len(dm.EMPRESAS), 36)
        self.assertEqual(len({e["id"] for e in dm.EMPRESAS}), 36)
        conteo = {c: sum(1 for e in dm.EMPRESAS if e["capa"] == c) for c in range(1, 6)}
        self.assertEqual(conteo, {1: 6, 2: 5, 3: 5, 4: 12, 5: 8})

    def test_socios_coherentes(self):
        for e in dm.EMPRESAS:
            if e["participacion_holding_pct"] < 100:
                self.assertTrue(e["tiene_socios"], e["nombre"])
            if e["tiene_socios"] and e["participacion_holding_pct"] == 100:
                self.fail(f"Empresa con socios y 100%: {e['nombre']}")

    def test_campos_obligatorios(self):
        requeridos = {
            "empresa_id", "empresa", "capa", "division", "mes", "origen_dato",
            "version_cierre", "dia_habil_entrega", "participacion_holding_pct",
            "tiene_socios", "unidad_medida", "base_inicial", "altas", "bajas",
            "ticket_promedio_referencia", "headcount", "ingresos_netos",
            "costos_directos", "opex", "depreciacion", "impuestos", "capex",
            "delta_capital_trabajo", "capital_invertido",
        }
        for r in dm.REGISTROS:
            self.assertTrue(requeridos.issubset(r.keys()), r["id_registro"])


class TestRegistros(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = vm.enriquecer_todos(dm.REGISTROS)
        cls.alertas = vm.generar_alertas(cls.rows)

    def test_volumen_y_periodo(self):
        self.assertEqual(len(self.rows), 36 * 6)
        self.assertEqual(len({r["mes"] for r in self.rows}), 6)
        self.assertEqual({r["mes"] for r in self.rows}, {m["id"] for m in dm.MESES})

    def test_dominios(self):
        self.assertTrue({r["origen_dato"] for r in self.rows} <= set(dm.ORIGENES))
        self.assertTrue({r["version_cierre"] for r in self.rows} <= set(dm.VERSIONES))
        for r in self.rows:
            self.assertTrue(1 <= r["dia_habil_entrega"] <= 12)
            self.assertGreaterEqual(r["capital_invertido"], 0)
            self.assertGreaterEqual(r["ingresos_intercompania"], 0)
            self.assertLessEqual(r["ingresos_intercompania"], r["ingresos_netos"] + 0.01)

    def test_formulas(self):
        for r in self.rows:
            ebitda = r["ingresos_netos"] - r["costos_directos"] - r["opex"]
            self.assertAlmostEqual(r["ebitda"], ebitda, places=2)
            self.assertAlmostEqual(
                r["fcf"],
                r["ebitda"] - r["impuestos"] - r["delta_capital_trabajo"] - r["capex"],
                places=2,
            )
            self.assertAlmostEqual(
                r["nopat"], (r["ebitda"] - r["depreciacion"]) * (1 - dm.TASA_IMPUESTO), places=2
            )
            if r["capital_invertido"] > 0:
                self.assertAlmostEqual(
                    r["roic_pct"], r["nopat"] * 12 / r["capital_invertido"] * 100, places=6
                )
            if r["ingresos_netos"] > 0:
                self.assertAlmostEqual(
                    r["margen_ebitda_pct"], r["ebitda"] / r["ingresos_netos"] * 100, places=6
                )
            if r["base_inicial"] > 0:
                self.assertAlmostEqual(r["churn_pct"], r["bajas"] / r["base_inicial"] * 100, places=6)
            self.assertEqual(r["base_cierre"], r["base_inicial"] + r["altas"] - r["bajas"])

    def test_reglas_validacion(self):
        for r in self.rows:
            self.assertEqual(r["cumple_sla"], r["dia_habil_entrega"] <= 5)
            self.assertEqual(r["alerta_sla"], r["dia_habil_entrega"] > 5)
            proyeccion = r["base_cierre"] * r["ticket_promedio_referencia"]
            if proyeccion > 0:
                self.assertAlmostEqual(r["proyeccion_fisica"], proyeccion, places=2)
                self.assertEqual(
                    r["alerta_fisico"], abs(r["desviacion_fisico_pct"]) > 15.0
                )
            else:
                self.assertFalse(r["alerta_fisico"])
            self.assertEqual(r["alerta_caja"], r["ebitda"] > 0 and r["fcf"] < 0)

    def test_alertas(self):
        total_flags = (
            sum(1 for r in self.rows if r["alerta_sla"])
            + sum(1 for r in self.rows if r["alerta_fisico"])
            + sum(1 for r in self.rows if r["alerta_caja"])
        )
        self.assertEqual(len(self.alertas), total_flags)
        # Cada registro puede generar hasta 3 alertas; el conteo de tipos debe cuadrar.
        por_tipo = {t: sum(1 for a in self.alertas if a["tipo"] == t) for t in {
            "SLA de cierre", "Inconsistencia físico-contable", "Caja vs. utilidad"
        }}
        self.assertEqual(por_tipo["SLA de cierre"], sum(1 for r in self.rows if r["alerta_sla"]))
        self.assertEqual(
            por_tipo["Inconsistencia físico-contable"], sum(1 for r in self.rows if r["alerta_fisico"])
        )
        self.assertEqual(por_tipo["Caja vs. utilidad"], sum(1 for r in self.rows if r["alerta_caja"]))

    def test_agregacion_por_empresa(self):
        filas = vm.por_empresa(self.rows, self.alertas)
        self.assertEqual(len(filas), 36)
        for f in filas:
            originales = [r for r in self.rows if r["empresa_id"] == f["empresa_id"]]
            self.assertAlmostEqual(f["ingresos"], sum(r["ingresos_netos"] for r in originales), places=2)
            self.assertAlmostEqual(f["ebitda"], sum(r["ebitda"] for r in originales), places=2)
            self.assertAlmostEqual(f["fcf"], sum(r["fcf"] for r in originales), places=2)

    def test_kpis(self):
        k = vm.kpis(self.rows)
        self.assertEqual(k["empresas"], 36)
        self.assertAlmostEqual(k["ingresos"], k["ingresos_brutos"] - k["intercompania"], places=2)
        self.assertGreater(k["ebitda"], 0)
        self.assertGreater(k["capital"], 0)
        self.assertGreater(k["roic_pct"], 0)

    def test_determinismo(self):
        otra = dm.generar_registros()
        self.assertEqual(len(otra), len(dm.REGISTROS))
        for a, b in zip(dm.REGISTROS, otra):
            self.assertEqual(a["ingresos_netos"], b["ingresos_netos"])
            self.assertEqual(a["dia_habil_entrega"], b["dia_habil_entrega"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
