"""
state.py
========
Estado reactivo de la Control Tower.

Un único `State` gobierna los filtros de las cuatro vistas y expone variables
calculadas (KPIs, figuras Plotly, tablas preformateadas) para que las páginas
solo se ocupen de la composición visual.

Decisiones de diseño:
- Los filtros son acumulativos (mes, capa, división, origen, socios, estado).
- Las tablas se agregan por empresa en el periodo filtrado, para evitar 252 filas.
- El detalle siempre muestra los 6 meses completos de la empresa seleccionada.
- Los KPIs del ecosistema eliminan ingresos y margen intercompañía.
"""

from __future__ import annotations

from typing import Any

import plotly.graph_objects as go
import reflex as rx

import formatting as f
import validators as v
from components import charts
from data_mock import CAPAS, DIVISIONES, EMPRESAS, ESTADOS, MESES, ORIGENES, REGISTROS
from palette import DEEP, GREEN, MUTED, P600, PURPLE, TEXT

# ---------------------------------------------------------------------------
# Datos base (deterministas, calculados una sola vez al importar el módulo)
# ---------------------------------------------------------------------------
ROWS = v.enriquecer_todos(REGISTROS)
ALERTAS = v.generar_alertas(ROWS)
EMPRESA_BY_ID = {e["id"]: e for e in EMPRESAS}

OPCIONES_MES = ["Todos"] + [m["label"] for m in MESES]
OPCIONES_CAPA = ["Todas"] + [f"Capa {i}" for i in range(1, 6)]
OPCIONES_DIVISION = ["Todas"] + DIVISIONES
OPCIONES_ORIGEN = ["Todos"] + ORIGENES
OPCIONES_ESTADO = ["Todos"] + ESTADOS


class State(rx.State):
    """Estado compartido por Pulso, Matriz, Eficiencia y Censo."""

    # --- Filtros -----------------------------------------------------------
    mes: str = "Todos"
    paleta: str = "pal-1"
    tema_oscuro: bool = False
    capa: str = "Todas"
    division: str = "Todas"
    origen: str = "Todos"
    solo_socios: bool = False
    estado_censo: str = "Todos"

    # --- Detalle -----------------------------------------------------------
    empresa_sel: str = ""
    detalle_abierto: bool = False

    # --- Eventos -----------------------------------------------------------
    def set_mes(self, value: str):
        self.mes = value

    def set_capa(self, value: str):
        self.capa = value

    def set_division(self, value: str):
        self.division = value

    def set_origen(self, value: str):
        self.origen = value

    def set_solo_socios(self, value: bool):
        self.solo_socios = bool(value)

    def set_estado_censo(self, value: str):
        self.estado_censo = value

    def ver_empresa(self, empresa_id: str):
        self.empresa_sel = empresa_id
        self.detalle_abierto = True

    def cerrar_detalle(self, abierto: bool):
        self.detalle_abierto = bool(abierto)

    def limpiar_filtros(self):
        self.mes = "Todos"
        self.capa = "Todas"
        self.division = "Todas"
        self.origen = "Todos"
        self.solo_socios = False
        self.estado_censo = "Todos"

    # --- Filtrado ----------------------------------------------------------
    @rx.var
    def filtrados(self) -> list[dict[str, Any]]:
        """Registros que cumplen los filtros globales."""
        out = []
        for r in ROWS:
            if self.mes != "Todos" and r["mes_label"] != self.mes:
                continue
            if self.capa != "Todas" and r["capa_nombre"] != self.capa:
                continue
            if self.division != "Todas" and r["division"] != self.division:
                continue
            if self.origen != "Todos" and r["origen_dato"] != self.origen:
                continue
            if self.solo_socios and not r["tiene_socios"]:
                continue
            out.append(r)
        out.sort(key=lambda r: (r["mes"], r["capa"], -r["ingresos_netos"]))
        return out

    @rx.var
    def alertas_filtradas(self) -> list[dict[str, Any]]:
        out = []
        for a in ALERTAS:
            if self.mes != "Todos" and a["mes_label"] != self.mes:
                continue
            if self.capa != "Todas" and a["capa_nombre"] != self.capa:
                continue
            if self.division != "Todas" and a["division"] != self.division:
                continue
            if self.origen != "Todos" and a["origen_dato"] != self.origen:
                continue
            if self.solo_socios and not a["tiene_socios"]:
                continue
            out.append(a)
        return out

    @rx.var
    def censo_filtrados(self) -> list[dict[str, Any]]:
        if self.estado_censo == "Todos":
            return self.filtrados
        return [r for r in self.filtrados if r["estado"] == self.estado_censo]

    @rx.var
    def censo_alertas(self) -> list[dict[str, Any]]:
        if self.estado_censo == "Todos":
            return self.alertas_filtradas
        return [a for a in self.alertas_filtradas if a["estado"] == self.estado_censo]

    @rx.var
    def rows_empresa(self) -> list[dict[str, Any]]:
        return v.por_empresa(self.filtrados, self.alertas_filtradas)

    @rx.var
    def rows_censo(self) -> list[dict[str, Any]]:
        return v.por_empresa(self.censo_filtrados, self.censo_alertas)

    @rx.var
    def n_meses(self) -> int:
        return max(1, len({r["mes"] for r in self.filtrados}))

    # --- Títulos dinámicos -------------------------------------------------
    @rx.var
    def hay_datos(self) -> bool:
        return len(self.filtrados) > 0

    @rx.var
    def scope_titulo(self) -> str:
        partes: list[str] = []
        partes.append(self.mes if self.mes != "Todos" else f"{MESES[0]['label']} – {MESES[-1]['label']}")
        if self.capa != "Todas":
            partes.append(self.capa)
        if self.division != "Todas":
            partes.append(self.division)
        if self.origen != "Todos":
            partes.append(self.origen)
        if self.solo_socios:
            partes.append("socios terceros")
        return " · ".join(partes)

    @rx.var
    def titulo_pulso(self) -> str:
        return "Pulso del Holding — " + self.scope_titulo

    @rx.var
    def titulo_matriz(self) -> str:
        return "Matriz por Capas — " + self.scope_titulo

    @rx.var
    def titulo_eficiencia(self) -> str:
        return "Eficiencia, Sinergias y Socios — " + self.scope_titulo

    @rx.var
    def titulo_censo(self) -> str:
        extra = "" if self.estado_censo == "Todos" else f" · {self.estado_censo}"
        return "Censo, SLA y Calidad de Datos — " + self.scope_titulo + extra

    # --- KPIs Pulso --------------------------------------------------------
    @rx.var
    def kpis_pulso(self) -> dict[str, Any]:
        raw = v.kpis(self.filtrados)
        conversion = raw["fcf"] / raw["ebitda"] * 100 if raw["ebitda"] else 0.0
        return {
            **raw,
            "ingresos_fmt": f.usd_m(raw["ingresos"]),
            "brutos_fmt": f.usd_m(raw["ingresos_brutos"]),
            "ic_fmt": f.usd_m(raw["intercompania"]),
            "ebitda_fmt": f.usd_m(raw["ebitda"]),
            "margen_fmt": f.pct(raw["margen_ebitda_pct"]),
            "fcf_fmt": f.usd_m(raw["fcf"]),
            "roic_fmt": f.pct(raw["roic_pct"]),
            "capital_fmt": f.usd_m(raw["capital"]),
            "conversion_fmt": f.pct(conversion),
            "facturacion_detalle": f"{int(raw['empresas'])} unidades · {self.scope_titulo}",
            "ebitda_detalle": f"{raw['empresas']} unidades · {f.num(raw['headcount'])} colaboradores",
            "margen_detalle": f"EBITDA {f.usd_m(raw['ebitda'])} · umbral 15%",
            "fcf_detalle": f"Conversión {f.pct(conversion)} del EBITDA",
            "roic_detalle": f"Capital {f.usd_m(raw['capital'])} · costo 15%",
            "margen_color": f.color_semaforo(v.semaforo_margen(raw["margen_ebitda_pct"])),
            "margen_esquema": f.esquema_semaforo(v.semaforo_margen(raw["margen_ebitda_pct"])),
            "roic_color": f.color_semaforo(v.semaforo_roic(raw["roic_pct"])),
            "roic_esquema": f.esquema_semaforo(v.semaforo_roic(raw["roic_pct"])),
            "fcf_color": f.color_semaforo(v.semaforo_fcf(raw["fcf"])),
            "churn_fmt": f.pct(raw["churn_pct"]),
        }

    @rx.var
    def insights(self) -> list[dict[str, str]]:
        """Tres lecturas ejecutivas que cambian con los filtros."""
        rows = self.rows_empresa
        if not rows:
            return []
        top = max(rows, key=lambda r: r["ingresos"])
        mejor = max(rows, key=lambda r: r["roic_pct"])
        capas = v.por_capa(self.filtrados)
        cap4 = next((c for c in capas if c["capa"] == 4), None)
        total_capital = sum(c["capital"] for c in capas)
        ebitda_positivo = sum(max(c["ebitda"], 0) for c in capas)
        share_cap = cap4["capital"] / total_capital * 100 if cap4 and total_capital else 0
        share_ebitda = cap4["ebitda"] / ebitda_positivo * 100 if cap4 and ebitda_positivo else 0
        con_caja_negativa = [c["nombre"] for c in capas if c["fcf"] < 0]
        k = self.kpis_pulso

        return [
            {
                "etiqueta": "Facturar no es retornar",
                "texto": (
                    f"{top['empresa']} lidera ingresos con {f.usd_m(top['ingresos'])} y un ROIC de "
                    f"{f.pct(top['roic_pct'])}. En cambio, {mejor['empresa']} logra {f.pct(mejor['roic_pct'])} "
                    f"con {f.usd_m(mejor['ingresos'])} de facturación."
                ),
                "color": P600,
            },
            {
                "etiqueta": "Dónde está el capital",
                "texto": (
                    f"Capa 4 concentra {f.pct(share_cap, 0)} del capital invertido y aporta "
                    f"{f.pct(share_ebitda, 0)} del EBITDA positivo. El capital no está necesariamente "
                    "donde está el retorno."
                ),
                "color": PURPLE,
            },
            {
                "etiqueta": "Caja del ecosistema",
                "texto": (
                    f"El FCF consolidado es {k['fcf_fmt']}. "
                    + (
                        f"Consumen caja: {', '.join(con_caja_negativa)}. "
                        if con_caja_negativa
                        else "Todas las capas generan caja en el periodo. "
                    )
                    + "Priorizar CAPEX y capital de trabajo en las capas que hoy financian al resto."
                ),
                "color": GREEN,
            },
        ]

    # --- Tablas preformateadas --------------------------------------------
    @rx.var
    def filas_matriz(self) -> list[dict[str, Any]]:
        out = []
        for r in self.rows_empresa:
            source = EMPRESA_BY_ID.get(r["empresa_id"], {})
            out.append(
                {
                    **r,
                    "capa_corta": f"Capa {r['capa']}",
                    "capa_color": CAPAS[int(r["capa"])]["color"],
                    "holding_fmt": f.pct(r["participacion_holding_pct"], 0),
                    "ingresos_fmt": f.usd_m(r["ingresos"]),
                    "ebitda_fmt": f.usd_m(r["ebitda"]),
                    "margen_fmt": f.pct(r["margen_ebitda_pct"]),
                    "margen_color": f.color_semaforo(r["semaforo_margen"]),
                    "margen_esquema": f.esquema_semaforo(r["semaforo_margen"]),
                    "fcf_fmt": f.usd_m(r["fcf"]),
                    "fcf_color": f.color_semaforo(r["semaforo_fcf"]),
                    "fcf_esquema": f.esquema_semaforo(r["semaforo_fcf"]),
                    "roic_fmt": f.pct(r["roic_pct"]),
                    "roic_color": f.color_semaforo(r["semaforo_roic"]),
                    "roic_esquema": f.esquema_semaforo(r["semaforo_roic"]),
                    "opex_fmt": f.pct(r["opex_ingresos_pct"]),
                    "opex_color": f.color_semaforo(r["semaforo_opex"]),
                    "opex_esquema": f.esquema_semaforo(r["semaforo_opex"]),
                    "sla_fmt": f.pct(r["sla_pct"], 0),
                    "sla_esquema": f.esquema_semaforo(r["semaforo_sla"]),
                    "version": r["version_cierre"],
                    "version_color": f.esquema_version(r["version_cierre"]),
                    "tiene_alertas": int(r["alertas"]) > 0,
                    "nota": source.get("nota_censo", ""),
                    "sector": source.get("sector", r["sector"]),
                    "unidad": r["unidad_medida"],
                }
            )
        return out

    @rx.var
    def filas_censo(self) -> list[dict[str, Any]]:
        out = []
        for r in self.rows_censo:
            out.append(
                {
                    **r,
                    "capa_corta": f"Capa {r['capa']}",
                    "capa_color": CAPAS[int(r["capa"])]["color"],
                    "holding_fmt": f.pct(r["participacion_holding_pct"], 0),
                    "ingresos_fmt": f.usd_m(r["ingresos"]),
                    "ebitda_fmt": f.usd_m(r["ebitda"]),
                    "margen_fmt": f.pct(r["margen_ebitda_pct"]),
                    "sla_fmt": f.pct(r["sla_pct"], 0),
                    "dia_fmt": f"Día {r['dia_habil_entrega']}",
                    "sla_esquema": f.esquema_semaforo(r["semaforo_sla"]),
                    "sla_color": f.color_semaforo(r["semaforo_sla"]),
                    "version": r["version_cierre"],
                    "version_color": f.esquema_version(r["version_cierre"]),
                    "estado_color": f.color_estado(r["estado"]),
                    "alertas": int(r["alertas"]),
                    "tiene_alertas": int(r["alertas"]) > 0,
                    "nota": r["nota_censo"],
                    "origen": r["origen_dato"],
                }
            )
        return out

    @rx.var
    def filas_eficiencia(self) -> list[dict[str, Any]]:
        out = []
        for r in sorted(self.rows_empresa, key=lambda x: -x["ingresos"]):
            carga = r["gasto_holding_asignado"] / r["ingresos"] * 100 if r["ingresos"] else 0
            out.append(
                {
                    **r,
                    "capa_corta": f"Capa {r['capa']}",
                    "capa_color": CAPAS[int(r["capa"])]["color"],
                    "socios_label": "Sí" if r["tiene_socios"] else "No",
                    "socios_color": "amber" if r["tiene_socios"] else "gray",
                    "holding_fmt": f.pct(r["participacion_holding_pct"], 0),
                    "ingresos_fmt": f.usd_m(r["ingresos"]),
                    "opex_fmt": f.pct(r["opex_ingresos_pct"]),
                    "opex_color": f.color_semaforo(r["semaforo_opex"]),
                    "opex_esquema": f.esquema_semaforo(r["semaforo_opex"]),
                    "productividad_fmt": f.usd_k(r["ingreso_por_empleado"]),
                    "margen_fmt": f.pct(r["margen_ebitda_pct"]),
                    "margen_color": f.color_semaforo(r["semaforo_margen"]),
                    "ebitda_atribuible_fmt": f.usd_m(r["ebitda"] * r["participacion_holding_pct"] / 100),
                    "carga_corp_fmt": f.pct(carga),
                    "carga_corp_pct": carga,
                    "headcount_fmt": f.num(r["headcount"]),
                }
            )
        return out

    @rx.var
    def filas_top(self) -> list[dict[str, Any]]:
        filas = sorted(self.rows_empresa, key=lambda r: -r["ebitda"])[:10]
        return [
            {
                **r,
                "capa_corta": f"Capa {r['capa']}",
                "capa_color": CAPAS[int(r["capa"])]["color"],
                "ingresos_fmt": f.usd_m(r["ingresos"]),
                "ebitda_fmt": f.usd_m(r["ebitda"]),
                "margen_fmt": f.pct(r["margen_ebitda_pct"]),
                "margen_color": f.color_semaforo(r["semaforo_margen"]),
                "roic_fmt": f.pct(r["roic_pct"]),
                "roic_color": f.color_semaforo(r["semaforo_roic"]),
                "fcf_fmt": f.usd_m(r["fcf"]),
                "fcf_color": f.color_semaforo(r["semaforo_fcf"]),
            }
            for r in filas
        ]

    @rx.var
    def resumen_capas(self) -> list[dict[str, Any]]:
        out = []
        for c in v.por_capa(self.filtrados):
            out.append(
                {
                    **c,
                    "capa_corta": c["nombre"],
                    "ingresos_fmt": f.usd_m(c["ingresos"]),
                    "margen_fmt": f.pct(c["margen_pct"]),
                    "roic_fmt": f.pct(c["roic_pct"]),
                    "fcf_fmt": f.usd_m(c["fcf"]),
                    "margen_color": f.color_semaforo(v.semaforo_margen(c["margen_pct"])),
                    "roic_color": f.color_semaforo(v.semaforo_roic(c["roic_pct"])),
                    "fcf_color": f.color_semaforo(v.semaforo_fcf(c["fcf"])),
                    "empresas_fmt": f.num(c["empresas"]),
                }
            )
        return out

    @rx.var
    def kpis_eficiencia(self) -> dict[str, Any]:
        rows = self.filtrados
        if not rows:
            return {
                "opex_fmt": "—",
                "productividad_fmt": "—",
                "atribuible_fmt": "—",
                "atribuible_pct_fmt": "—",
                "socios_fmt": "—",
                "socios_pct_fmt": "—",
                "carga_fmt": "—",
                "brecha_fmt": "—",
                "headcount_fmt": "—",
                "socios_count": 0,
                "productividad_detalle": "Sin datos",
                "atribuible_detalle": "Sin datos",
                "socios_detalle": "Sin datos",
                "carga_detalle": "Sin datos",
            }
        raw = v.kpis(rows)
        n_meses = max(1, len({r["mes"] for r in rows}))
        total_ingresos = sum(r["ingresos_netos"] for r in rows)
        total_ebitda = sum(r["ebitda"] for r in rows)
        atribuible = sum(r["ebitda"] * r["participacion_holding_pct"] / 100 for r in rows)
        socios = [r for r in rows if r["tiene_socios"]]
        no_socios = [r for r in rows if not r["tiene_socios"]]
        ingresos_socios = sum(r["ingresos_netos"] for r in socios)
        carga_socios = (
            sum(r["gasto_holding_asignado"] for r in socios) / ingresos_socios * 100
            if ingresos_socios
            else 0
        )
        ingresos_no_socios = sum(r["ingresos_netos"] for r in no_socios)
        carga_no_socios = (
            sum(r["gasto_holding_asignado"] for r in no_socios) / ingresos_no_socios * 100
            if ingresos_no_socios
            else 0
        )
        productividad = raw["ingresos"] / n_meses * 12 / max(raw["headcount"], 1)
        atribuible_pct = atribuible / total_ebitda * 100 if total_ebitda else 0
        carga_total = sum(r["gasto_holding_asignado"] for r in rows) / total_ingresos * 100 if total_ingresos else 0
        brecha = carga_no_socios - carga_socios
        return {
            "opex_fmt": f.pct(raw["opex_ingresos_pct"]),
            "productividad_fmt": f.usd_k(productividad),
            "atribuible_fmt": f.usd_m(atribuible),
            "atribuible_pct_fmt": f.pct(atribuible_pct),
            "socios_fmt": f.num(len({r["empresa_id"] for r in socios})),
            "socios_pct_fmt": f.pct(ingresos_socios / total_ingresos * 100 if total_ingresos else 0),
            "carga_fmt": f.pct(carga_total),
            "brecha_fmt": f.pct(brecha),
            "headcount_fmt": f.num(raw["headcount"]),
            "socios_count": len({r["empresa_id"] for r in socios}),
            "total_ebitda": total_ebitda,
            "productividad_detalle": f"Anualizado · {f.num(raw['headcount'])} colaboradores",
            "atribuible_detalle": f"{f.pct(atribuible_pct)} del EBITDA de las filiales",
            "socios_detalle": f"{f.pct(ingresos_socios / total_ingresos * 100 if total_ingresos else 0)} de los ingresos del grupo",
            "carga_detalle": f"Brecha socios vs. filiales propias: {f.pct(brecha)}",
        }

    @rx.var
    def comparativa_disponible(self) -> bool:
        ids = {r["empresa_id"] for r in self.rows_empresa}
        return "E03" in ids and "E04" in ids

    @rx.var
    def comparativa_seguros(self) -> dict[str, str]:
        rows = self.rows_empresa
        inter = next((r for r in rows if r["empresa_id"] == "E03"), None)
        canal = next((r for r in rows if r["empresa_id"] == "E04"), None)
        if not inter or not canal:
            return {}
        ratio = canal["ingresos"] / inter["ingresos"] * 100 if inter["ingresos"] else 0
        return {
            "int_ingresos": f.usd_m(inter["ingresos"]),
            "int_ebitda": f.usd_m(inter["ebitda"]),
            "int_margen": f.pct(inter["margen_ebitda_pct"]),
            "int_roic": f.pct(inter["roic_pct"]),
            "int_opex": f.pct(inter["opex_ingresos_pct"]),
            "int_headcount": f.num(inter["headcount"]),
            "int_polizas": f.num(inter["base_cierre"]),
            "canal_ingresos": f.usd_m(canal["ingresos"]),
            "canal_ebitda": f.usd_m(canal["ebitda"]),
            "canal_margen": f.pct(canal["margen_ebitda_pct"]),
            "canal_roic": f.pct(canal["roic_pct"]),
            "canal_opex": f.pct(canal["opex_ingresos_pct"]),
            "canal_headcount": f.num(canal["headcount"]),
            "canal_polizas": f.num(canal["base_cierre"]),
            "ratio_fmt": f.pct(ratio, 1),
            "mensaje": (
                f"Canal Alterno representa {f.pct(ratio, 1)} de los ingresos de La Internacional, "
                f"pero su margen ({f.pct(canal['margen_ebitda_pct'])}) y ROIC ({f.pct(canal['roic_pct'])}) "
                "deben leerse por separado: hoy opera dentro de Comercializa."
            ),
        }

    @rx.var
    def filas_socios(self) -> list[dict[str, Any]]:
        return [r for r in self.filas_eficiencia if r["tiene_socios"]]

    # --- Censo / calidad ---------------------------------------------------
    @rx.var
    def kpis_censo(self) -> dict[str, Any]:
        rows = self.censo_filtrados
        if not rows:
            return {
                "empresas_fmt": "0",
                "sla_fmt": "—",
                "def_fmt": "—",
                "preliminar_fmt": "—",
                "alertas_fmt": "—",
                "impacto_fmt": "—",
                "registros_fmt": "0",
                "sin_cerrar_fmt": "—",
                "origen_top": "—",
                "dia_promedio_fmt": "—",
                "empresas_detalle": "Sin datos",
                "sla_detalle": "Sin datos",
                "def_detalle": "Sin datos",                "preliminar_detalle": "Sin datos",
                "alertas_detalle": "Sin datos",
                "impacto_detalle": "Sin datos",
            }
        sla = sum(1 for r in rows if r["cumple_sla"]) / len(rows) * 100
        definitivo = sum(1 for r in rows if r["version_cierre"] == "Definitivo") / len(rows) * 100
        preliminar = sum(1 for r in rows if r["version_cierre"] == "Preliminar") / len(rows) * 100
        alertas = self.censo_alertas
        impacto = sum(a["impacto_usd"] for a in alertas)
        conteo_origen: dict[str, int] = {}
        for r in rows:
            conteo_origen[r["origen_dato"]] = conteo_origen.get(r["origen_dato"], 0) + 1
        origen_top = max(conteo_origen, key=conteo_origen.get) if conteo_origen else "—"
        dias = [int(r["dia_habil_entrega"]) for r in rows]
        ultimo_por_empresa: dict[str, str] = {}
        for r in sorted(rows, key=lambda x: x["mes"]):
            ultimo_por_empresa[r["empresa_id"]] = r["version_cierre"]
        total_empresas = len(ultimo_por_empresa)
        sin_cerrar = sum(1 for version in ultimo_por_empresa.values() if version != "Definitivo")
        con_cierre = total_empresas - sin_cerrar
        altas_alerta = sum(1 for a in alertas if a["severidad"] == "Alta")
        return {
            "empresas_fmt": f.num(len({r["empresa_id"] for r in rows})),
            "sla_fmt": f.pct(sla),
            "def_fmt": f.pct(definitivo),
            "preliminar_fmt": f.pct(preliminar),
            "alertas_fmt": f.num(len(alertas)),
            "impacto_fmt": f.usd_m(impacto),
            "registros_fmt": f.num(len(rows)),
            "sin_cerrar_fmt": f.num(sin_cerrar),
            "origen_top": origen_top,
            "dia_promedio_fmt": f"{sum(dias) / len(dias):,.1f}",
            "empresas_detalle": f"{f.num(len(rows))} registros · {len({r['capa'] for r in rows})} capas",
            "sla_detalle": f"{sum(dias) / len(dias):,.1f} días hábiles promedio",
            "def_detalle": f"{con_cierre} de {total_empresas} empresas con cierre definitivo en el último mes",
            "preliminar_detalle": f"{f.pct(preliminar)} de los registros del periodo",
            "alertas_detalle": f"{altas_alerta} de severidad alta",
            "impacto_detalle": "Ingresos y caja sujetos a revisión",
        }

    @rx.var
    def filas_alertas(self) -> list[dict[str, Any]]:
        out = []
        for a in self.censo_alertas[:30]:
            if a["severidad"] == "Alta":
                color = "red"
            elif a["severidad"] == "Media":
                color = "amber"
            else:
                color = "gray"
            out.append(
                {
                    **a,
                    "impacto_fmt": f.usd_m(a["impacto_usd"]),
                    "severidad_color": color,
                    "mes_corto": a["mes_label"],
                    "capa_corta": f"Capa {a['capa']}",
                }
            )
        return out

    @rx.var
    def total_alertas(self) -> int:
        return len(self.censo_alertas)

    # --- Figuras -----------------------------------------------------------
    @rx.var
    def fig_burbuja(self) -> go.Figure:
        charts.usar_paleta(self.paleta)
        return charts.burbuja(self.rows_empresa)

    @rx.var
    def fig_tendencia(self) -> go.Figure:
        charts.usar_paleta(self.paleta)
        return charts.tendencia(self.filtrados)

    @rx.var
    def fig_opex(self) -> go.Figure:
        charts.usar_paleta(self.paleta)
        return charts.opex(self.rows_empresa)

    @rx.var
    def fig_cascada(self) -> go.Figure:
        charts.usar_paleta(self.paleta)
        return charts.cascada(self.filtrados)

    @rx.var
    def fig_productividad(self) -> go.Figure:
        charts.usar_paleta(self.paleta)
        return charts.productividad(self.rows_empresa)

    @rx.var
    def fig_origen(self) -> go.Figure:
        charts.usar_paleta(self.paleta)
        return charts.origen(self.censo_filtrados)

    @rx.var
    def fig_sla(self) -> go.Figure:
        charts.usar_paleta(self.paleta)
        return charts.sla_capa(self.censo_filtrados)

    @rx.var
    def fig_seguros(self) -> go.Figure:
        charts.usar_paleta(self.paleta)
        return charts.seguros(self.filtrados)

    @rx.var
    def fig_detalle(self) -> go.Figure:
        if not self.empresa_sel:
            return charts.vacia("Selecciona una empresa")
        return charts.detalle(v.serie_empresa(ROWS, self.empresa_sel))

    # --- Detalle de empresa ------------------------------------------------
    @rx.var
    def detalle_info(self) -> dict[str, str]:
        vacio = {
            "empresa": "",
            "empresa_id": "",
            "sector": "",
            "capa": "",
            "capa_color": MUTED,
            "estado": "",
            "estado_color": "gray",
            "holding": "",
            "holding_label": "",
            "socios": "",
            "socios_label": "",
            "origen": "",
            "version": "",
            "version_color": "gray",
            "unidad": "",
            "nota": "",
        }
        if not self.empresa_sel:
            return vacio
        emp = EMPRESA_BY_ID.get(self.empresa_sel)
        if not emp:
            return vacio
        serie = v.serie_empresa(ROWS, self.empresa_sel)
        ultima = serie[-1] if serie else None
        return {
            "empresa": emp["nombre"],
            "empresa_id": emp["id"],
            "sector": emp["sector"],
            "capa": f"Capa {emp['capa']} · {emp['capa_titulo']}",
            "capa_color": CAPAS[int(emp["capa"])]["color"],
            "estado": emp["estado"],
            "estado_color": f.esquema_estado(emp["estado"]),
            "holding": f.pct(emp["participacion_holding_pct"], 0),
            "holding_label": f"Holding {f.pct(emp['participacion_holding_pct'], 0)}",
            "socios": "Sí" if emp["tiene_socios"] else "No",
            "socios_label": f"Socios: {'Sí' if emp['tiene_socios'] else 'No'}",
            "origen": ultima["origen_dato"] if ultima else emp["origen_primario"],
            "version": ultima["version_cierre"] if ultima else "—",
            "version_color": f.esquema_version(ultima["version_cierre"]) if ultima else "gray",
            "unidad": emp["unidad_medida"],
            "nota": emp["nota_censo"],
        }

    @rx.var
    def detalle_kpis(self) -> list[dict[str, str]]:
        if not self.empresa_sel:
            return [{"label": "Sin datos", "valor": "—", "color": MUTED}]
        emp = EMPRESA_BY_ID.get(self.empresa_sel)
        if not emp:
            return [{"label": "Sin datos", "valor": "—", "color": MUTED}]
        scope = [r for r in self.filtrados if r["empresa_id"] == self.empresa_sel]
        alerts = [a for a in self.alertas_filtradas if a["empresa_id"] == self.empresa_sel]
        agg_rows = v.por_empresa(scope, alerts)
        agg = agg_rows[0] if agg_rows else None
        if not agg:
            return [{"label": "Sin datos", "valor": "—", "color": MUTED}]
        return [
            {"label": "Ingresos", "valor": f.usd_m(agg["ingresos"]), "color": DEEP},
            {"label": "EBITDA", "valor": f.usd_m(agg["ebitda"]), "color": GREEN},
            {
                "label": "Margen EBITDA",
                "valor": f.pct(agg["margen_ebitda_pct"]),
                "color": f.color_semaforo(agg["semaforo_margen"]),
            },
            {
                "label": "ROIC",
                "valor": f.pct(agg["roic_pct"]),
                "color": f.color_semaforo(agg["semaforo_roic"]),
            },
            {"label": "FCF", "valor": f.usd_m(agg["fcf"]), "color": f.color_semaforo(agg["semaforo_fcf"])},
            {"label": "Capital", "valor": f.usd_m(agg["capital"]), "color": PURPLE},
        ]

    def toggle_tema(self):
        self.tema_oscuro = not self.tema_oscuro

    @rx.var
    def tema_class(self) -> str:
        return "tema-oscuro" if self.tema_oscuro else ""

    def set_paleta(self, valor: str):
        self.paleta = valor
        charts.usar_paleta(valor)

    @rx.var
    def paleta_ui(self) -> dict[str, str]:
        mapa = {
            "pal-1": ("#071a3a", "#0b3fa8", "#0e7490"),
            "pal-2": ("#3a1c07", "#b45309", "#ea580c"),
            "pal-3": ("#06282b", "#0f5257", "#10b981"),
            "pal-4": ("#3b2f5e", "#8b7fd4", "#f0a6ca"),
        }
        a, b, c = mapa.get(self.paleta, mapa["pal-1"])
        return {
            "hero": f"linear-gradient(120deg, {a} 0%, {b} 55%, {c} 100%)",
            "side": f"linear-gradient(180deg, {a} 0%, {b} 55%, {c} 100%)",
            "accent": b,
        }

    @rx.var
    def cambios(self) -> list[dict[str, str]]:
        """Variacion del ultimo mes contra el anterior, por unidad e indicador."""
        out: list[dict[str, str]] = []
        for e in EMPRESAS:
            serie = v.serie_empresa(ROWS, e["id"])
            if len(serie) < 2:
                continue
            prev, cur = serie[-2], serie[-1]
            for campo, etiqueta in (("roic_pct", "ROIC"), ("fcf", "FCF"), ("margen_ebitda_pct", "MARGEN")):
                antes, ahora = float(prev[campo]), float(cur[campo])
                if antes == 0:
                    continue
                var = (ahora - antes) / abs(antes) * 100
                if abs(var) < 2:
                    continue
                out.append({
                    "empresa": e["nombre"][:16],
                    "indicador": etiqueta,
                    "variacion": f"{var:+.1f}%".replace(".", ","),
                    "sube": "1" if var > 0 else "",
                    "delta": abs(var),
                })
        out.sort(key=lambda d: -d["delta"])
        return out[:16]

    @rx.var
    def detalle_pyl(self) -> list[dict[str, str]]:
        """Estado de resultados del periodo para la unidad seleccionada."""
        if not self.empresa_sel:
            return []
        serie = v.serie_empresa(ROWS, self.empresa_sel)
        if not serie:
            return []

        def total(campo: str) -> float:
            return sum(float(r[campo]) for r in serie)

        ingresos = total("ingresos_netos")
        costos = total("costos_directos")
        bruto = ingresos - costos
        opex = total("opex")
        ebitda = total("ebitda")
        dep = total("depreciacion")
        ebit = ebitda - dep
        imp = total("impuestos")
        nopat = ebit - imp
        capex = total("capex")
        wc = total("delta_capital_trabajo")
        fcf = total("fcf")
        lineas = [
            ("Ingresos netos", ingresos, "base", ""),
            ("(−) Costos directos", -costos, "menos", ""),
            ("= Margen bruto", bruto, "subtotal", f.pct(bruto / ingresos * 100 if ingresos else 0)),
            ("(−) OPEX", -opex, "menos", f.pct(opex / ingresos * 100 if ingresos else 0)),
            ("= EBITDA", ebitda, "total", f.pct(ebitda / ingresos * 100 if ingresos else 0)),
            ("(−) Depreciación", -dep, "menos", ""),
            ("= EBIT", ebit, "subtotal", ""),
            ("(−) Impuestos", -imp, "menos", ""),
            ("= NOPAT", nopat, "subtotal", ""),
            ("(−) CAPEX", -capex, "menos", ""),
            ("(−) Δ Capital de trabajo", -wc, "menos", ""),
            ("= Flujo de caja libre", fcf, "total", ""),
        ]
        color = {
            "base": MUTED,
            "menos": MUTED,
            "subtotal": TEXT,
            "total": GREEN if ebitda >= 0 else RED,
        }
        return [
            {
                "concepto": nombre,
                "valor": f.usd_m(valor),
                "margen": nota,
                "tipo": tipo,
                "color": (GREEN if valor >= 0 else RED) if tipo == "total" else color[tipo],
                "fuerte": "700" if tipo in ("subtotal", "total") else "450",
            }
            for nombre, valor, tipo, nota in lineas
        ]

    @rx.var
    def detalle_fuente(self) -> list[dict[str, str]]:
        """Registro simulado que alimenta el cierre de la unidad."""
        if not self.empresa_sel:
            return []
        return [
            {
                "mes": r["mes_label"],
                "origen": r["origen_dato"],
                "version": r["version_cierre"],
                "version_color": f.esquema_version(r["version_cierre"]),
                "dia": f"Día {r['dia_habil_entrega']}",
                "base": f.num(r["base_cierre"]),
                "unidad": r["unidad_medida"],
                "ticket": f.usd(r["ticket_promedio_referencia"], 2),
                "ingresos": f.usd_m(r["ingresos_netos"]),
            }
            for r in v.serie_empresa(ROWS, self.empresa_sel)
        ]

    @rx.var
    def detalle_tabla(self) -> list[dict[str, str]]:
        if not self.empresa_sel:
            return []
        filas: list[dict[str, str]] = []
        for r in v.serie_empresa(ROWS, self.empresa_sel):
            filas.append(
                {
                    "mes": r["mes_label"],
                    "base": f.num(r["base_cierre"]),
                    "altas": f.num(r["altas"]),
                    "bajas": f.num(r["bajas"]),
                    "ingresos": f.usd_m(r["ingresos_netos"]),
                    "ebitda": f.usd_m(r["ebitda"]),
                    "fcf": f.usd_m(r["fcf"]),
                    "version": r["version_cierre"],
                    "version_color": f.esquema_version(r["version_cierre"]),
                    "dia": f"Día {r['dia_habil_entrega']}",
                    "sla_color": f.esquema_semaforo(r["semaforo_sla"]),
                    "desviacion": f.pct(r["desviacion_fisico_pct"]),
                    "desviacion_color": f.esquema_semaforo(r["semaforo_desviacion"]),
                }
            )
        return filas

    @rx.var
    def detalle_alertas(self) -> list[dict[str, str]]:
        if not self.empresa_sel:
            return []
        return [
            {
                "tipo": a["tipo"],
                "severidad": a["severidad"],
                "detalle": a["detalle"],
                "color": "red" if a["severidad"] == "Alta" else "amber",
            }
            for a in self.alertas_filtradas
            if a["empresa_id"] == self.empresa_sel
        ][:4]

    @rx.var
    def detalle_n_alertas(self) -> int:
        if not self.empresa_sel:
            return 0
        return len([a for a in self.alertas_filtradas if a["empresa_id"] == self.empresa_sel])

