"""
validators.py
=============
Motor de métricas y reglas de validación del Holding.

Centraliza las fórmulas del diccionario técnico para que el dashboard, el
manual y las pruebas hablen exactamente el mismo idioma:

    EBITDA            = Ingresos netos - Costos directos - OPEX
    Margen EBITDA (%) = EBITDA / Ingresos netos x 100
    FCF               = EBITDA - Impuestos operativos - Δ Capital de trabajo - CAPEX
    NOPAT             = (EBITDA - Depreciación) x (1 - t)
    ROIC (%)          = NOPAT anualizado / Capital invertido promedio x 100
    Churn (%)         = Bajas del periodo / Base inicial x 100
    OPEX / Ingresos   = OPEX / Ingresos netos x 100
    Ingreso/Empleado  = Ingresos netos x 12 / Headcount
    SLA de cierre     = Día hábil de entrega <= 5

Reglas automáticas:
    1. SLA de 5 días hábiles.
    2. Inconsistencia físico-contable (> 15% vs. proyección física x ticket).
    3. Alerta de caja vs. utilidad (EBITDA > 0 y FCF < 0).
"""

from __future__ import annotations

from collections import defaultdict
from typing import Any, Iterable

from data_mock import CAPAS, MES_CORTO, MES_LABEL, MESES, TASA_IMPUESTO

# ---------------------------------------------------------------------------
# Umbrales de negocio (los mismos que se explican en el manual)
# ---------------------------------------------------------------------------
LIMITE_SLA_DIAS = 5
UMBRAL_DESVIACION_FISICO_PCT = 15.0
COSTO_CAPITAL_PCT = 15.0

UMBRALES = {
    "margen_ebitda": {"verde": 15.0, "ambar": 5.0},   # >=15 verde; 5-15 ámbar; <5 rojo
    "roic": {"verde": 15.0, "ambar": 8.0},            # >=15 verde; 8-15 ámbar; <8 rojo
    "opex_ingresos": {"verde": 35.0, "ambar": 55.0},  # <=35 verde; 35-55 ámbar; >55 rojo
    "desviacion_fisico": {"verde": 10.0, "ambar": 15.0},
    "sla": {"verde": 5, "ambar": 8},
}


def _safe_div(numerador: float, denominador: float, default: float = 0.0) -> float:
    return numerador / denominador if denominador else default


def semaforo_margen(valor: float) -> str:
    if valor >= UMBRALES["margen_ebitda"]["verde"]:
        return "verde"
    if valor >= UMBRALES["margen_ebitda"]["ambar"]:
        return "ambar"
    return "rojo"


def semaforo_roic(valor: float) -> str:
    if valor >= UMBRALES["roic"]["verde"]:
        return "verde"
    if valor >= UMBRALES["roic"]["ambar"]:
        return "ambar"
    return "rojo"


def semaforo_fcf(valor: float) -> str:
    return "verde" if valor >= 0 else "rojo"


def semaforo_opex(valor: float) -> str:
    if valor <= UMBRALES["opex_ingresos"]["verde"]:
        return "verde"
    if valor <= UMBRALES["opex_ingresos"]["ambar"]:
        return "ambar"
    return "rojo"


def semaforo_sla(dia_habil: int) -> str:
    if dia_habil <= UMBRALES["sla"]["verde"]:
        return "verde"
    if dia_habil <= UMBRALES["sla"]["ambar"]:
        return "ambar"
    return "rojo"


def semaforo_desviacion(valor_abs: float) -> str:
    if valor_abs <= UMBRALES["desviacion_fisico"]["verde"]:
        return "verde"
    if valor_abs <= UMBRALES["desviacion_fisico"]["ambar"]:
        return "ambar"
    return "rojo"


# ---------------------------------------------------------------------------
# Enriquecimiento: una fila cruda -> una fila con todas las métricas
# ---------------------------------------------------------------------------
def enriquecer(registro: dict[str, Any]) -> dict[str, Any]:
    """Calcula métricas derivadas sin mutar el registro original."""
    r = dict(registro)
    ingresos = float(r["ingresos_netos"])
    costos = float(r["costos_directos"])
    opex = float(r["opex"])
    depreciacion = float(r["depreciacion"])
    impuestos = float(r["impuestos"])
    capex = float(r["capex"])
    delta_wc = float(r["delta_capital_trabajo"])
    capital = float(r["capital_invertido"])
    base_inicial = float(r["base_inicial"])
    bajas = float(r["bajas"])
    altas = float(r["altas"])
    base_cierre = float(r["base_cierre"])
    ticket = float(r["ticket_promedio_referencia"])
    headcount = max(1, int(r["headcount"]))
    ic = float(r["ingresos_intercompania"])
    holding_pct = float(r["participacion_holding_pct"])

    ebitda = ingresos - costos - opex
    margen_ebitda = _safe_div(ebitda, ingresos) * 100
    margen_bruto = _safe_div(ingresos - costos, ingresos) * 100
    ebit = ebitda - depreciacion
    nopat = ebit * (1 - TASA_IMPUESTO)
    roic = _safe_div(nopat * 12, capital) * 100
    fcf = ebitda - impuestos - delta_wc - capex
    opex_ingresos = _safe_div(opex, ingresos) * 100
    ingreso_empleado = _safe_div(ingresos * 12, headcount)
    churn = _safe_div(bajas, base_inicial) * 100
    proyeccion_fisica = base_cierre * ticket
    desviacion = _safe_div(ingresos - proyeccion_fisica, proyeccion_fisica) * 100
    # Margen intercompañía a eliminar en la consolidación
    ebitda_ic = ic * max(margen_ebitda / 100, 0.0)
    nopat_ic = ebitda_ic * (1 - TASA_IMPUESTO)

    r.update(
        {
            "ebitda": ebitda,
            "margen_ebitda_pct": margen_ebitda,
            "margen_bruto_pct": margen_bruto,
            "ebit": ebit,
            "nopat": nopat,
            "roic_pct": roic,
            "fcf": fcf,
            "opex_ingresos_pct": opex_ingresos,
            "ingreso_por_empleado": ingreso_empleado,
            "churn_pct": churn,
            "altas_netas": altas - bajas,
            "proyeccion_fisica": proyeccion_fisica,
            "desviacion_fisico_pct": desviacion,
            "cumple_sla": int(r["dia_habil_entrega"]) <= LIMITE_SLA_DIAS,
            "alerta_sla": int(r["dia_habil_entrega"]) > LIMITE_SLA_DIAS,
            "alerta_fisico": proyeccion_fisica > 0 and abs(desviacion) > UMBRAL_DESVIACION_FISICO_PCT,
            "alerta_caja": ebitda > 0 and fcf < 0,
            "ebitda_atribuible": ebitda * holding_pct / 100,
            "ebitda_intercompania": ebitda_ic,
            "nopat_intercompania": nopat_ic,
            "ebitda_consolidado": ebitda - ebitda_ic,
            "nopat_consolidado": nopat - nopat_ic,
            "cash_conversion_pct": _safe_div(fcf, ebitda) * 100,
            "semaforo_margen": semaforo_margen(margen_ebitda),
            "semaforo_roic": semaforo_roic(roic),
            "semaforo_fcf": semaforo_fcf(fcf),
            "semaforo_opex": semaforo_opex(opex_ingresos),
            "semaforo_sla": semaforo_sla(int(r["dia_habil_entrega"])),
            "semaforo_desviacion": semaforo_desviacion(abs(desviacion)),
        }
    )
    return r


def enriquecer_todos(registros: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    return [enriquecer(r) for r in registros]


# ---------------------------------------------------------------------------
# Reglas de validación automática
# ---------------------------------------------------------------------------
def generar_alertas(registros: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Devuelve una lista plana de excepciones con contexto y acción sugerida."""
    alertas: list[dict[str, Any]] = []
    for r in registros:
        comun = {
            "empresa_id": r["empresa_id"],
            "empresa": r["empresa"],
            "capa": r["capa"],
            "capa_nombre": r["capa_nombre"],
            "division": r["division"],
            "estado": r["estado"],
            "mes": r["mes"],
            "mes_label": r["mes_label"],
            "origen_dato": r["origen_dato"],
            "version_cierre": r["version_cierre"],
            "dia_habil_entrega": int(r["dia_habil_entrega"]),
            "tiene_socios": bool(r["tiene_socios"]),
        }
        if not r["cumple_sla"]:
            dia = int(r["dia_habil_entrega"])
            alertas.append(
                {
                    **comun,
                    "id": f"{r['id_registro']}-SLA",
                    "tipo": "SLA de cierre",
                    "severidad": "Alta" if dia >= 9 else "Media",
                    "detalle": f"Entrega en el día hábil {dia}; el límite son 5 días hábiles.",
                    "accion": "Escalar a Finanzas y PMO; activar plan de recuperación del cierre.",
                    "impacto_usd": 0.0,
                }
            )
        if r["alerta_fisico"]:
            desv = float(r["desviacion_fisico_pct"])
            sentido = "por encima" if desv > 0 else "por debajo"
            alertas.append(
                {
                    **comun,
                    "id": f"{r['id_registro']}-FIS",
                    "tipo": "Inconsistencia físico-contable",
                    "severidad": "Alta" if abs(desv) >= 25 else "Media",
                    "detalle": (
                        f"Ingresos {abs(desv):.1f}% {sentido} de la proyección física "
                        f"({r['base_cierre']:,} {r['unidad_medida'].lower()} x "
                        f"USD {r['ticket_promedio_referencia']:,.2f} = "
                        f"USD {r['proyeccion_fisica']:,.0f})."
                    ),
                    "accion": "Conciliar facturación contra base/suscriptores y revisar corte de ingresos.",
                    "impacto_usd": abs(float(r["ingresos_netos"]) - float(r["proyeccion_fisica"])),
                }
            )
        if r["alerta_caja"]:
            alertas.append(
                {
                    **comun,
                    "id": f"{r['id_registro']}-CAJA",
                    "tipo": "Caja vs. utilidad",
                    "severidad": "Alta" if float(r["fcf"]) < -0.05 * max(float(r["ingresos_netos"]), 1) else "Media",
                    "detalle": (
                        f"EBITDA positivo por USD {r['ebitda']:,.0f}, pero FCF negativo por "
                        f"USD {r['fcf']:,.0f} (CAPEX USD {r['capex']:,.0f} + ΔWC "
                        f"USD {r['delta_capital_trabajo']:,.0f})."
                    ),
                    "accion": "Revisar perfil de CAPEX, capital de trabajo y cobranza; validar si es inversión o fuga.",
                    "impacto_usd": abs(float(r["fcf"])),
                }
            )
    orden = {"Alta": 0, "Media": 1, "Baja": 2}
    alertas.sort(key=lambda a: (orden.get(a["severidad"], 9), -a["impacto_usd"], a["mes"]))
    for i, a in enumerate(alertas, start=1):
        a["orden"] = i
    return alertas


def resumen_alertas(alertas: list[dict[str, Any]]) -> dict[str, Any]:
    por_tipo: dict[str, int] = defaultdict(int)
    por_severidad: dict[str, int] = defaultdict(int)
    for a in alertas:
        por_tipo[a["tipo"]] += 1
        por_severidad[a["severidad"]] += 1
    return {
        "total": len(alertas),
        "por_tipo": dict(por_tipo),
        "por_severidad": dict(por_severidad),
        "altas": por_severidad.get("Alta", 0),
        "medias": por_severidad.get("Media", 0),
        "impacto_usd": sum(a["impacto_usd"] for a in alertas),
    }


# ---------------------------------------------------------------------------
# Agregaciones del ecosistema
# ---------------------------------------------------------------------------
def kpis(registros: list[dict[str, Any]]) -> dict[str, float]:
    """KPIs consolidados del conjunto filtrado (netos de intercompañía)."""
    if not registros:
        return {
            "empresas": 0,
            "ingresos_brutos": 0.0,
            "intercompania": 0.0,
            "ingresos": 0.0,
            "ebitda": 0.0,
            "margen_ebitda_pct": 0.0,
            "fcf": 0.0,
            "roic_pct": 0.0,
            "capital": 0.0,
            "nopat_anual": 0.0,
            "churn_pct": 0.0,
            "opex_ingresos_pct": 0.0,
            "headcount": 0,
            "alertas": 0,
        }

    meses = {r["mes"] for r in registros}
    n_meses = max(1, len(meses))
    ingresos_brutos = sum(r["ingresos_netos"] for r in registros)
    intercompania = sum(r["ingresos_intercompania"] for r in registros)
    ingresos = ingresos_brutos - intercompania
    ebitda = sum(r["ebitda_consolidado"] for r in registros)
    fcf = sum(r["fcf"] for r in registros)
    nopat_anual = sum(r["nopat_consolidado"] for r in registros) / n_meses * 12
    capital_prom = sum(r["capital_invertido"] for r in registros) / n_meses
    base_ini = sum(r["base_inicial"] for r in registros)
    bajas = sum(r["bajas"] for r in registros)
    opex = sum(r["opex"] for r in registros)
    headcount = _headcount_ultimo_mes(registros)

    return {
        "empresas": len({r["empresa_id"] for r in registros}),
        "ingresos_brutos": ingresos_brutos,
        "intercompania": intercompania,
        "ingresos": ingresos,
        "ebitda": ebitda,
        "margen_ebitda_pct": _safe_div(ebitda, ingresos) * 100,
        "fcf": fcf,
        "roic_pct": _safe_div(nopat_anual, capital_prom) * 100,
        "capital": capital_prom,
        "nopat_anual": nopat_anual,
        "churn_pct": _safe_div(bajas, base_ini) * 100,
        "opex_ingresos_pct": _safe_div(opex, ingresos) * 100,
        "headcount": headcount,
        "alertas": sum(1 for r in registros if r["alerta_sla"] or r["alerta_fisico"] or r["alerta_caja"]),
    }


def _headcount_ultimo_mes(registros: list[dict[str, Any]]) -> int:
    """Suma el headcount de la última foto disponible por empresa (evita duplicar)."""
    ultimo: dict[str, tuple[str, int]] = {}
    for r in registros:
        actual = ultimo.get(r["empresa_id"])
        if actual is None or r["mes"] > actual[0]:
            ultimo[r["empresa_id"]] = (r["mes"], int(r["headcount"]))
    return sum(v[1] for v in ultimo.values())


def por_empresa(
    registros: list[dict[str, Any]], alertas: list[dict[str, Any]] | None = None
) -> list[dict[str, Any]]:
    """Agrega por empresa en el periodo filtrado y deja campos listos para tabla."""
    grupos: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in registros:
        grupos[r["empresa_id"]].append(r)

    alertas_por_empresa: dict[str, int] = defaultdict(int)
    for a in alertas or []:
        alertas_por_empresa[a["empresa_id"]] += 1

    filas: list[dict[str, Any]] = []
    for empresa_id, rows in grupos.items():
        rows = sorted(rows, key=lambda x: x["mes"])
        n = len(rows)
        ultima = rows[-1]
        ingresos = sum(r["ingresos_netos"] for r in rows)
        intercompania = sum(r["ingresos_intercompania"] for r in rows)
        ebitda = sum(r["ebitda"] for r in rows)
        ebitda_cons = sum(r["ebitda_consolidado"] for r in rows)
        fcf = sum(r["fcf"] for r in rows)
        opex = sum(r["opex"] for r in rows)
        nopat_cons = sum(r["nopat_consolidado"] for r in rows)
        capital = sum(r["capital_invertido"] for r in rows) / n
        base_ini = sum(r["base_inicial"] for r in rows)
        bajas = sum(r["bajas"] for r in rows)
        sla_ok = sum(1 for r in rows if r["cumple_sla"])
        margen = _safe_div(ebitda, ingresos) * 100
        roic = _safe_div(nopat_cons / n * 12, capital) * 100
        opex_pct = _safe_div(opex, ingresos) * 100
        churn = _safe_div(bajas, base_ini) * 100
        headcount = int(ultima["headcount"])
        filas.append(
            {
                "empresa_id": empresa_id,
                "empresa": ultima["empresa"],
                "capa": ultima["capa"],
                "capa_nombre": ultima["capa_nombre"],
                "capa_titulo": ultima["capa_titulo"],
                "division": ultima["division"],
                "sector": ultima["sector"],
                "estado": ultima["estado"],
                "unidad_medida": ultima["unidad_medida"],
                "tiene_socios": ultima["tiene_socios"],
                "participacion_holding_pct": ultima["participacion_holding_pct"],
                "origen_dato": ultima["origen_dato"],
                "version_cierre": ultima["version_cierre"],
                "dia_habil_entrega": int(ultima["dia_habil_entrega"]),
                "mes": ultima["mes"],
                "mes_label": ultima["mes_label"],
                "n_meses": n,
                "ingresos": ingresos,
                "ingresos_netos_consolidados": ingresos - intercompania,
                "intercompania": intercompania,
                "ebitda": ebitda,
                "ebitda_consolidado": ebitda_cons,
                "margen_ebitda_pct": margen,
                "fcf": fcf,
                "roic_pct": roic,
                "opex": opex,
                "opex_ingresos_pct": opex_pct,
                "capital": capital,
                "churn_pct": churn,
                "base_cierre": int(ultima["base_cierre"]),
                "altas": sum(r["altas"] for r in rows),
                "bajas": int(bajas),
                "headcount": headcount,
                "ingreso_por_empleado": _safe_div(ingresos * 12 / n, headcount),
                "gasto_holding_asignado": sum(r["gasto_holding_asignado"] for r in rows),
                "sla_pct": sla_ok / n * 100,
                "alertas": alertas_por_empresa.get(empresa_id, 0),
                "nota_censo": ultima["nota_censo"],
                "semaforo_margen": semaforo_margen(margen),
                "semaforo_fcf": semaforo_fcf(fcf),
                "semaforo_roic": semaforo_roic(roic),
                "semaforo_opex": semaforo_opex(opex_pct),
                "semaforo_sla": semaforo_sla(int(ultima["dia_habil_entrega"])),
            }
        )
    filas.sort(key=lambda f: (f["capa"], -f["ingresos"]))
    return filas


def por_capa(registros: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Agregado por capa para gráficos de ecosistema."""
    grupos: dict[int, list[dict[str, Any]]] = defaultdict(list)
    for r in registros:
        grupos[r["capa"]].append(r)
    salida = []
    for capa in range(1, 6):
        rows = grupos.get(capa, [])
        if not rows:
            salida.append(
                {
                    "capa": capa,
                    "nombre": CAPAS[capa]["nombre"],
                    "titulo": CAPAS[capa]["titulo"],
                    "color": CAPAS[capa]["color"],
                    "empresas": 0,
                    "ingresos": 0.0,
                    "ebitda": 0.0,
                    "margen_pct": 0.0,
                    "fcf": 0.0,
                    "roic_pct": 0.0,
                    "capital": 0.0,
                }
            )
            continue
        n = len({r["mes"] for r in rows})
        ingresos = sum(r["ingresos_netos"] - r["ingresos_intercompania"] for r in rows)
        ebitda = sum(r["ebitda_consolidado"] for r in rows)
        capital = sum(r["capital_invertido"] for r in rows) / n
        nopat = sum(r["nopat_consolidado"] for r in rows) / n * 12
        salida.append(
            {
                "capa": capa,
                "nombre": CAPAS[capa]["nombre"],
                "titulo": CAPAS[capa]["titulo"],
                "color": CAPAS[capa]["color"],
                "empresas": len({r["empresa_id"] for r in rows}),
                "ingresos": ingresos,
                "ebitda": ebitda,
                "margen_pct": _safe_div(ebitda, ingresos) * 100,
                "fcf": sum(r["fcf"] for r in rows),
                "roic_pct": _safe_div(nopat, capital) * 100,
                "capital": capital,
            }
        )
    return salida


def serie_empresa(registros: list[dict[str, Any]], empresa_id: str) -> list[dict[str, Any]]:
    """Serie mensual completa (6 meses) de una empresa, para el modal de detalle."""
    rows = sorted(
        [r for r in registros if r["empresa_id"] == empresa_id],
        key=lambda x: x["mes"],
    )
    return rows


def contexto_titulo(mes: str, capa: str, division: str) -> str:
    """Título dinámico legible según filtros activos."""
    partes = []
    if mes != "Todos":
        partes.append(MES_LABEL.get(mes, mes))
    else:
        partes.append(f"{MESES[0]['label']} – {MESES[-1]['label']}")
    if capa != "Todas":
        partes.append(capa)
    if division != "Todas":
        partes.append(division)
    return " · ".join(partes)


def etiqueta_mes(mes: str) -> str:
    return MES_CORTO.get(mes, mes)


__all__ = [
    "COSTO_CAPITAL_PCT",
    "LIMITE_SLA_DIAS",
    "UMBRAL_DESVIACION_FISICO_PCT",
    "contexto_titulo",
    "enriquecer",
    "enriquecer_todos",
    "etiqueta_mes",
    "generar_alertas",
    "kpis",
    "por_capa",
    "por_empresa",
    "resumen_alertas",
    "serie_empresa",
]
