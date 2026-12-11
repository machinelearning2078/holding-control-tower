"""
data_mock.py
============
Capa de simulación de fuentes heterogéneas del Holding.

Genera un padrón determinista de 36 unidades (5 capas estratégicas) y 6 meses
de registros mensuales con variables físicas, financieras y de gobierno del
dato: origen, versión de cierre, día hábil de entrega, participación del
holding, socios terceros, headcount y capital invertido.

El objetivo no es "inventar cifras bonitas", sino reproducir las fricciones
reales del cierre: ERPs distintos, Excel manuales, entregas tardías, versiones
preliminares y desviaciones entre el volumen físico y la facturación.

Todos los valores son simulados y deterministas (SEED fija). La moneda es USD.
"""

from __future__ import annotations

import random
from typing import Any

from palette import CAPA_1, CAPA_2, CAPA_3, CAPA_4, CAPA_5

# ---------------------------------------------------------------------------
# Parámetros generales
# ---------------------------------------------------------------------------
SEED = 20261210
TASA_IMPUESTO = 0.35          # tasa corporativa usada para NOPAT / impuestos
TASA_DEPRECIACION_MENSUAL = 0.0075  # ~9% anual sobre capital invertido
MESES: list[dict[str, str]] = [
    {"id": "2026-06", "label": "Jun 2026", "corto": "Jun"},
    {"id": "2026-07", "label": "Jul 2026", "corto": "Jul"},
    {"id": "2026-08", "label": "Ago 2026", "corto": "Ago"},
    {"id": "2026-09", "label": "Sep 2026", "corto": "Sep"},
    {"id": "2026-10", "label": "Oct 2026", "corto": "Oct"},
    {"id": "2026-11", "label": "Nov 2026", "corto": "Nov"},
]
MES_LABEL = {m["id"]: m["label"] for m in MESES}
MES_CORTO = {m["id"]: m["corto"] for m in MESES}

CAPAS: dict[int, dict[str, str]] = {
    1: {
        "nombre": "Capa 1",
        "titulo": "Facturación · core actual",
        "descripcion": "Comité semanal: flujo de caja, EBITDA, SLA de servicio y optimización de costos.",
        "color": CAPA_1,
    },
    2: {
        "nombre": "Capa 2",
        "titulo": "Posible facturación · crecimiento",
        "descripcion": "Comité quincenal: desbloqueo de canales, brecha de ventas e integración de procesos.",
        "color": CAPA_2,
    },
    3: {
        "nombre": "Capa 3",
        "titulo": "Lanzamientos · PMO",
        "descripcion": "Seguimiento semanal: hitos, presupuesto de inversión y salida al mercado.",
        "color": CAPA_3,
    },
    4: {
        "nombre": "Capa 4",
        "titulo": "Mantenimiento · sostenibles",
        "descripcion": "Revisión mensual: control patrimonial, activos y costo operativo mínimo.",
        "color": CAPA_4,
    },
    5: {
        "nombre": "Capa 5",
        "titulo": "En evaluación · reestructuración",
        "descripcion": "Quincenal: diligencia de valor, viabilidad financiera y gobernanza.",
        "color": CAPA_5,
    },
}

ORIGENES = ["ERP / SAEPLUS", "BD SQL", "Plantilla Excel", "Manual"]
VERSIONES = ["Preliminar", "Ajustado", "Definitivo"]


def _emp(
    id: str,
    nombre: str,
    capa: int,
    division: str,
    sector: str,
    unidad: str,
    holding: float,
    socios: bool,
    estado: str,
    origen: str,
    madurez: str,
    base: float = 0.0,
    ticket: float = 0.0,
    churn: float = 0.0,
    crecimiento: float = 0.0,
    gm: float = 0.50,
    opex: float = 0.30,
    capex: float = 0.02,
    capital: float = 0.0,
    headcount: int = 1,
    ic: float = 0.0,
    modelo: str = "fisico",
    ingreso_fijo: float = 0.0,
    opex_fijo: float = 0.0,
    wc: float = 0.04,
    hc_growth: float = 0.001,
    nota: str = "",
) -> dict[str, Any]:
    """Construye la ficha maestra de una empresa del padrón."""
    return {
        "id": id,
        "nombre": nombre,
        "capa": capa,
        "capa_nombre": CAPAS[capa]["nombre"],
        "capa_titulo": CAPAS[capa]["titulo"],
        "division": division,
        "sector": sector,
        "unidad_medida": unidad,
        "participacion_holding_pct": float(holding),
        "tiene_socios": bool(socios) or holding < 99.999,
        "estado": estado,
        "origen_primario": origen,
        "madurez_dato": madurez,
        "base": float(base),
        "ticket": float(ticket),
        "churn": float(churn),
        "crecimiento": float(crecimiento),
        "gm": float(gm),
        "opex_ratio": float(opex),
        "capex_ratio": float(capex),
        "capital_base": float(capital),
        "headcount_base": int(headcount),
        "ic_pct": float(ic),
        "modelo": modelo,
        "ingreso_fijo": float(ingreso_fijo),
        "opex_fijo": float(opex_fijo),
        "wc_ratio": float(wc),
        "hc_growth": float(hc_growth),
        "nota_censo": nota,
    }


# ---------------------------------------------------------------------------
# PADRÓN DE 36 UNIDADES
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# PADRÓN OFICIAL: 36 unidades identificadas (34 de la matriz + Clínica y Farmacias)
# Fuente: correo "Matriz de Priorización de Unidades del Holding" (dic-2026).
# Las 6 unidades restantes hasta 42 son registros contables aún no conciliados:
# no se modelan como empresas para no inventar razones sociales.
# ---------------------------------------------------------------------------
_ROSTER: list[tuple] = [
    # --- Capa 1 · Facturación / core actual (6) ---
    ("E01", "Corporación Fibex Telecom", 1, "Telecomunicaciones", "ISP / FTTH", "Suscriptores", 100, False, "Operativa", "ERP / SAEPLUS", "alta",
     dict(base=48_000, ticket=26.0, churn=0.011, crecimiento=0.0035, gm=0.62, opex=0.40, capex=0.085, capital=7_000_000, headcount=342,
          nota="Core de conectividad (Venezuela). Cierre desde SAEPLUS; base de suscriptores conciliada con facturación.")),
    ("E02", "Comercializa", 1, "Comercio y Distribución", "Distribución multicanal", "Transacciones", 100, False, "Operativa", "ERP / SAEPLUS", "media",
     dict(base=55_000, ticket=38.0, churn=0.018, crecimiento=0.002, gm=0.28, opex=0.20, capex=0.018, capital=5_000_000, headcount=214, wc=0.07,
          nota="Operación comercial del grupo. El Canal Alterno de Seguros se reporta aquí: falta separarlo como negocio independiente.")),
    ("E03", "Seguros La Internacional", 1, "Seguros", "Seguros generales", "Pólizas vigentes", 100, False, "Operativa", "ERP / SAEPLUS", "alta",
     dict(base=24_500, ticket=58.0, churn=0.012, crecimiento=0.004, gm=0.45, opex=0.24, capex=0.012, capital=4_000_000, headcount=121,
          nota="Aseguradora regulada. Prima emitida vs. pólizas vigentes: control de vigencia mensual.")),
    ("E04", "Auto Club", 1, "Servicios", "Asistencia y membresías", "Membresías", 100, False, "Operativa", "ERP / SAEPLUS", "media",
     dict(base=39_000, ticket=9.5, churn=0.020, crecimiento=0.003, gm=0.55, opex=0.30, capex=0.010, capital=1_500_000, headcount=58,
          nota="Servicio de asistencia. Ingreso recurrente por membresía; renovación mensual.")),
    ("E05", "Credix", 1, "Servicios Financieros", "Crédito digital", "Créditos activos", 80, True, "Operativa", "BD SQL", "media",
     dict(base=18_500, ticket=74.0, churn=0.025, crecimiento=0.012, gm=0.66, opex=0.38, capex=0.030, capital=8_000_000, headcount=86, wc=0.09,
          nota="Fintech con socio minoritario. Cartera y originación desde BD SQL; provisión en costo directo.")),
    ("E06", "Ávila Pay", 1, "Servicios Financieros", "Adquirencia y pagos", "Transacciones", 70, True, "Operativa", "BD SQL", "media",
     dict(base=310_000, ticket=3.40, churn=0.015, crecimiento=0.010, gm=0.58, opex=0.35, capex=0.035, capital=4_500_000, headcount=64, wc=0.06,
          nota="Medios de pago con socios. Conciliación transaccional contra liquidación del adquirente.")),
    # --- Capa 2 · Posible facturación / crecimiento en curso (5) ---
    ("E07", "Fibex República Dominicana", 2, "Telecomunicaciones", "ISP / FTTH", "Suscriptores", 100, False, "Operativa", "ERP / SAEPLUS", "media",
     dict(base=14_000, ticket=32.0, churn=0.018, crecimiento=0.012, gm=0.55, opex=0.42, capex=0.090, capital=3_200_000, headcount=96,
          nota="Operación internacional de Telecom (RD). Desbloqueo de canales comerciales.")),
    ("E08", "Fibex Perú", 2, "Telecomunicaciones", "ISP / FTTH", "Suscriptores", 100, False, "Operativa", "BD SQL", "media",
     dict(base=9_000, ticket=28.0, churn=0.022, crecimiento=0.020, gm=0.52, opex=0.45, capex=0.100, capital=2_800_000, headcount=74,
          nota="Operación internacional de Telecom (Perú). Brecha de ventas e integración de procesos.")),
    ("E09", "Sup. del Centro (Aprezio)", 2, "Comercio", "Supermercados", "Transacciones", 90, True, "Operativa", "ERP / SAEPLUS", "media",
     dict(base=120_000, ticket=22.0, churn=0.010, crecimiento=0.006, gm=0.24, opex=0.18, capex=0.020, capital=3_500_000, headcount=190, wc=0.06,
          nota="Retail alimentario. Margen bruto bajo y alta rotación de inventario.")),
    ("E10", "Distribuidora del Centro", 2, "Comercio y Distribución", "Distribución", "Transacciones", 100, False, "Operativa", "Plantilla Excel", "baja",
     dict(base=41_000, ticket=45.0, churn=0.015, crecimiento=0.004, gm=0.22, opex=0.17, capex=0.015, capital=2_200_000, headcount=88, wc=0.08,
          nota="Distribución con cierre en Excel manual: principal fuente de retraso del SLA.")),
    ("E11", "Distelnet", 2, "Telecomunicaciones", "ISP corporativo", "Suscriptores", 55, True, "Operativa", "BD SQL", "media",
     dict(base=5_200, ticket=110.0, churn=0.010, crecimiento=0.008, gm=0.58, opex=0.36, capex=0.070, capital=1_900_000, headcount=41,
          nota="ISP corporativo con socio minoritario. Contratos B2B y SLA de servicio.")),
    # --- Capa 3 · Lanzamientos / PMO (5) ---
    ("E12", "Crealo", 3, "Proyectos", "Agencia creativa", "Proyectos", 100, False, "En expansión", "Manual", "baja",
     dict(modelo="fijo", ingreso_fijo=42_000, gm=1.0, opex=0.55, capital=600_000, headcount=12,
          nota="Lanzamiento gobernado por PMO. Hitos, presupuesto de inversión y salida al mercado.")),
    ("E13", "Publinet", 3, "Proyectos", "Publicidad digital", "Proyectos", 100, False, "En expansión", "Manual", "baja",
     dict(modelo="fijo", ingreso_fijo=58_000, gm=1.0, opex=0.50, capital=900_000, headcount=16,
          nota="Lanzamiento gobernado por PMO. Foco en captación y modelo de precios.")),
    ("E14", "Conjunto Residencial El Ingenio", 3, "Inmobiliario", "Desarrollo residencial", "Unidades", 100, False, "En expansión", "Plantilla Excel", "baja",
     dict(modelo="fijo", ingreso_fijo=15_000, gm=1.0, opex=0.12, capital=6_500_000, headcount=6,
          nota="Proyecto inmobiliario en lanzamiento. Consume capital; control por hitos de obra y preventa.")),
    ("E15", "Clínica (por nombrar)", 3, "Salud", "Clínica", "Pacientes", 100, False, "En evaluación", "Manual", "baja",
     dict(base=2_600, ticket=180.0, churn=0.030, crecimiento=0.015, gm=0.55, opex=0.42, capex=0.060, capital=5_500_000, headcount=95,
          nota="Nombre oficial pendiente del listado de 42. Se incorpora a Capa 3 por pedido del Comité.")),
    ("E16", "Farmacias (por nombrar)", 3, "Salud", "Farmacias", "Transacciones", 100, False, "En evaluación", "Manual", "baja",
     dict(base=24_000, ticket=14.0, churn=0.015, crecimiento=0.010, gm=0.32, opex=0.24, capex=0.020, capital=2_000_000, headcount=64,
          nota="Nombre oficial pendiente del listado de 42. Se incorpora a Capa 3 por pedido del Comité.")),
    # --- Capa 4 · Mantenimiento / patrimonial (12) ---
    ("E17", "Contacto Conex", 4, "Servicios", "Contact center", "Minutos atendidos", 100, False, "Operativa", "ERP / SAEPLUS", "media",
     dict(base=180_000, ticket=1.80, churn=0.020, crecimiento=0.002, gm=0.52, opex=0.40, capex=0.008, capital=1_400_000, headcount=120,
          nota="Servicio recurrente de atención. Costo por minuto y ocupación como palancas.")),
    ("E18", "Smart Automata", 4, "Tecnología", "Automatización", "Proyectos", 100, False, "Operativa", "Manual", "media",
     dict(modelo="fijo", ingreso_fijo=35_000, gm=1.0, opex=0.45, capital=700_000, headcount=14,
          nota="Automatización de procesos. Capacidad transversal para el resto del ecosistema.")),
    ("E19", "Club Fibex", 4, "Servicios", "Club y membresías", "Membresías", 100, False, "Operativa", "Plantilla Excel", "media",
     dict(base=6_500, ticket=22.0, churn=0.020, crecimiento=0.002, gm=0.60, opex=0.35, capital=500_000, headcount=12,
          nota="Membresías y beneficios. Ingreso pasivo con costo operativo mínimo.")),
    ("E20", "Sociedad JAC", 4, "Patrimonial", "Sociedad de activos", "—", 100, False, "Patrimonial", "Manual", "baja",
     dict(modelo="fijo", ingreso_fijo=12_000, gm=1.0, opex=0.05, capital=1_200_000, headcount=2,
          nota="Sociedad patrimonial. Control de activos y renta pasiva.")),
    ("E21", "Metro Land", 4, "Inmobiliario", "Terrenos", "—", 100, False, "Patrimonial", "Manual", "baja",
     dict(modelo="fijo", ingreso_fijo=18_000, gm=1.0, opex=0.06, capital=3_000_000, headcount=3,
          nota="Tenencia de terrenos. Valor de realización por encima del rendimiento corriente.")),
    ("E22", "Fibex Wa Wey", 4, "Servicios", "Servicios varios", "—", 100, False, "Operativa", "Manual", "baja",
     dict(modelo="fijo", ingreso_fijo=9_000, gm=1.0, opex=0.30, capital=250_000, headcount=8,
          nota="Servicios operativos menores. Revisar razonabilidad de estructura.")),
    ("E23", "Proyecto Caraballeda", 4, "Inmobiliario", "Proyecto inmobiliario", "—", 100, False, "Patrimonial", "Manual", "baja",
     dict(modelo="fijo", ingreso_fijo=6_000, gm=1.0, opex=0.08, capital=4_000_000, headcount=2,
          nota="Proyecto patrimonial en pausa. Capital inmovilizado: candidato a decisión de salida.")),
    ("E24", "Proyecto C.C. Guatire", 4, "Inmobiliario", "Centro comercial", "—", 100, False, "Patrimonial", "Manual", "baja",
     dict(modelo="fijo", ingreso_fijo=22_000, gm=1.0, opex=0.10, capital=5_000_000, headcount=4,
          nota="Centro comercial. Renta y ocupación como indicadores de gestión.")),
    ("E25", "Sierra Verde", 4, "Patrimonial", "Activo inmobiliario", "—", 100, False, "Patrimonial", "Manual", "baja",
     dict(modelo="fijo", ingreso_fijo=8_000, gm=1.0, opex=0.05, capital=1_800_000, headcount=1,
          nota="Activo inmobiliario. Rentabilidad pasiva; sin operación comercial.")),
    ("E26", "Sierra Morena", 4, "Patrimonial", "Activo inmobiliario", "—", 100, False, "Patrimonial", "Manual", "baja",
     dict(modelo="fijo", ingreso_fijo=7_000, gm=1.0, opex=0.05, capital=1_600_000, headcount=1,
          nota="Activo inmobiliario. Rentabilidad pasiva; sin operación comercial.")),
    ("E27", "Fibex Nirgua", 4, "Telecomunicaciones", "Operación regional", "Suscriptores", 100, False, "Operativa", "Plantilla Excel", "baja",
     dict(base=3_200, ticket=24.0, churn=0.020, crecimiento=0.001, gm=0.48, opex=0.48, capital=600_000, headcount=18,
          nota="Operación regional de Telecom. Cierre manual y margen ajustado.")),
    ("E28", "Smart Buy", 4, "Comercio", "Retail", "Transacciones", 100, False, "Operativa", "ERP / SAEPLUS", "media",
     dict(base=15_000, ticket=30.0, churn=0.018, crecimiento=0.003, gm=0.26, opex=0.22, capital=800_000, headcount=30, wc=0.06,
          nota="Retail de conveniencia. Contribución marginal y rotación de inventario.")),
    # --- Capa 5 · En evaluación / reestructuración (8) ---
    ("E29", "Fibex La Guaira", 5, "Telecomunicaciones", "Operación regional", "Suscriptores", 100, False, "En liquidación", "Manual", "baja",
     dict(modelo="inactiva", opex_fijo=8_000, capital=150_000, headcount=2,
          nota="Operación regional en diagnóstico. Diligencia de valor y decisión de continuidad.")),
    ("E30", "Fibex Los Teques", 5, "Telecomunicaciones", "Operación regional", "Suscriptores", 100, False, "En liquidación", "Manual", "baja",
     dict(modelo="inactiva", opex_fijo=5_000, capital=90_000, headcount=1,
          nota="Operación regional en diagnóstico. Evaluar traspaso de cartera a Fibex Telecom.")),
    ("E31", "Fibex Aragua", 5, "Telecomunicaciones", "Operación regional", "Suscriptores", 100, False, "En liquidación", "Manual", "baja",
     dict(modelo="inactiva", opex_fijo=6_500, capital=60_000, headcount=2,
          nota="Operación regional en diagnóstico. Costo fijo sin base suficiente.")),
    ("E32", "Fibex Maturín", 5, "Telecomunicaciones", "Operación regional", "Suscriptores", 100, False, "En evaluación", "Manual", "baja",
     dict(modelo="inactiva", opex_fijo=3_000, capital=400_000, headcount=1,
          nota="Activo con inversión previa. Viabilidad financiera antes de nuevos aportes.")),
    ("E33", "Fibex Bejuma", 5, "Telecomunicaciones", "Operación regional", "Suscriptores", 100, False, "En liquidación", "Manual", "baja",
     dict(modelo="inactiva", opex_fijo=4_000, capital=120_000, headcount=1,
          nota="Operación regional en diagnóstico. Sin escala para sostener estructura.")),
    ("E34", "Century 21", 5, "Inmobiliario", "Franquicia inmobiliaria", "—", 100, False, "En evaluación", "Manual", "baja",
     dict(modelo="inactiva", opex_fijo=3_500, capital=80_000, headcount=1,
          nota="Franquicia con operación mínima. Revisar costo de mantener la marca.")),
    ("E35", "Niu Protector", 5, "Servicios", "Protección y seguridad", "—", 100, False, "En evaluación", "Manual", "baja",
     dict(modelo="inactiva", opex_fijo=12_000, capital=0, headcount=6,
          nota="Servicio en reestructuración. Sin capital invertido relevante; foco en estructura.")),
    ("E36", "Club de Emprendedores", 5, "Servicios", "Comunidad y programas", "—", 100, False, "En evaluación", "Manual", "baja",
     dict(modelo="inactiva", opex_fijo=3_000, capital=40_000, headcount=2,
          nota="Iniciativa de ecosistema. Medir aporte estratégico antes de asignar presupuesto.")),
]

EMPRESAS: list[dict[str, Any]] = [_emp(*fila[:11], **fila[11]) for fila in _ROSTER]

# Verificación de integridad del padrón
assert len(EMPRESAS) == 36, f"El padrón debe tener 36 unidades, tiene {len(EMPRESAS)}"
assert len({e["id"] for e in EMPRESAS}) == 36
assert all(1 <= e["capa"] <= 5 for e in EMPRESAS)
assert len({e["nombre"] for e in EMPRESAS}) == 36

DIVISIONES: list[str] = sorted({e["division"] for e in EMPRESAS})
ESTADOS: list[str] = sorted({e["estado"] for e in EMPRESAS})


# ---------------------------------------------------------------------------
# Generación de registros mensuales
# ---------------------------------------------------------------------------
def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def _version_cierre(m_idx: int, rng: random.Random) -> str:
    """Distribución de versiones según antigüedad del mes (el último está en curso)."""
    if m_idx <= 1:
        opciones = [("Definitivo", 0.85), ("Ajustado", 0.15)]
    elif m_idx == 2:
        opciones = [("Definitivo", 0.55), ("Ajustado", 0.35), ("Preliminar", 0.10)]
    elif m_idx == 3:
        opciones = [("Definitivo", 0.30), ("Ajustado", 0.50), ("Preliminar", 0.20)]
    elif m_idx == 4:
        opciones = [("Definitivo", 0.15), ("Ajustado", 0.45), ("Preliminar", 0.40)]
    else:
        opciones = [("Definitivo", 0.05), ("Ajustado", 0.30), ("Preliminar", 0.65)]
    return rng.choices([o[0] for o in opciones], weights=[o[1] for o in opciones], k=1)[0]


def generar_registros(seed: int = SEED) -> list[dict[str, Any]]:
    """Genera 36 unidades x 6 meses de registros crudos (sin métricas derivadas)."""
    rng = random.Random(seed)
    estacionalidad = [1.000, 0.970, 1.010, 1.040, 1.060, 1.100]
    registros: list[dict[str, Any]] = []

    for emp in EMPRESAS:
        base_prev = emp["base"]
        capital = emp["capital_base"]
        for m_idx, mes in enumerate(MESES):
            season = estacionalidad[m_idx]
            hc = max(1, round(emp["headcount_base"] * (1 + emp["hc_growth"] * m_idx)))

            # --- Variables físicas -------------------------------------------------
            if emp["modelo"] == "fisico":
                base_ini = base_prev
                churn_m = max(
                    0.0,
                    emp["churn"] * (1.0 + (0.08 if m_idx == 5 else 0.0)) * rng.uniform(0.88, 1.12),
                )
                growth_m = emp["crecimiento"] * rng.uniform(0.75, 1.25)
                bajas = int(round(base_ini * churn_m))
                altas = int(round(base_ini * max(0.0, churn_m + growth_m) * rng.uniform(0.90, 1.10)))
                base_cierre = max(0, base_ini + altas - bajas)
                ticket_ref = round(emp["ticket"] * (1 + 0.0035 * m_idx) * rng.uniform(0.99, 1.01), 2)
                proyeccion = base_cierre * ticket_ref
                factor_anomalia = 1.0
                # Anomalía intencional para el validador físico-contable (~12% de registros)
                if base_cierre > 0 and rng.random() < 0.12:
                    factor_anomalia = rng.choice([0.74, 0.79, 0.82, 1.20, 1.26])
                ingresos = proyeccion * rng.uniform(0.96, 1.04) * factor_anomalia
            elif emp["modelo"] == "fijo":
                base_ini = 0.0
                altas = 0
                bajas = 0
                base_cierre = 0
                ticket_ref = 0.0
                proyeccion = 0.0
                factor_anomalia = 1.0
                ingresos = emp["ingreso_fijo"] * season * (1 + emp["crecimiento"] * m_idx) * rng.uniform(0.97, 1.03)
            else:  # inactiva / fundación
                base_ini = 0.0
                altas = 0
                bajas = 0
                base_cierre = 0
                ticket_ref = 0.0
                proyeccion = 0.0
                factor_anomalia = 1.0
                ingresos = emp["ingreso_fijo"] * season

            # --- Estructura financiera homogénea ----------------------------------
            ramp = 0.004 * m_idx if emp["capa"] == 3 else 0.0
            gm = _clamp(emp["gm"] + rng.uniform(-0.015, 0.015) + ramp, 0.05, 0.98)
            opex_ratio = _clamp(emp["opex_ratio"] + rng.uniform(-0.012, 0.012) - ramp * 0.35, 0.02, 1.10)
            costos = ingresos * (1 - gm)
            opex = ingresos * opex_ratio + emp["opex_fijo"]
            ebitda = ingresos - costos - opex

            capex = ingresos * emp["capex_ratio"] * rng.uniform(0.80, 1.20)
            # Proyectos de expansión: picos de CAPEX que tensionan la caja
            if emp["id"] in {"E01", "E07", "E18", "E20", "E25"} and m_idx in (2, 4):
                capex += ingresos * rng.uniform(0.10, 0.22)

            depreciacion = capital * TASA_DEPRECIACION_MENSUAL
            impuestos = max(0.0, ebitda - depreciacion) * TASA_IMPUESTO * 0.90
            delta_wc = ingresos * emp["wc_ratio"] * rng.uniform(-0.8, 1.8)
            gasto_holding = ingresos * (0.009 if emp["tiene_socios"] else 0.015)
            if ingresos > 0:
                gasto_holding = max(500.0, gasto_holding)
            else:
                gasto_holding = 1_200.0

            # --- Gobierno del dato ------------------------------------------------
            origen = emp["origen_primario"]
            if emp["modelo"] != "inactiva" and rng.random() < 0.10:
                origen = rng.choice([o for o in ORIGENES if o != origen])
            dia_base = {"alta": 3.3, "media": 4.7, "baja": 6.1}[emp["madurez_dato"]]
            dia_habil = int(_clamp(round(rng.gauss(dia_base + (0.8 if m_idx == 5 else 0.0), 1.4)), 1, 12))
            version = _version_cierre(m_idx, rng)

            registros.append(
                {
                    "id_registro": f"REG-{len(registros) + 1:03d}",
                    "empresa_id": emp["id"],
                    "empresa": emp["nombre"],
                    "capa": emp["capa"],
                    "capa_nombre": emp["capa_nombre"],
                    "capa_titulo": emp["capa_titulo"],
                    "division": emp["division"],
                    "sector": emp["sector"],
                    "estado": emp["estado"],
                    "mes": mes["id"],
                    "mes_label": mes["label"],
                    "origen_dato": origen,
                    "version_cierre": version,
                    "dia_habil_entrega": dia_habil,
                    "participacion_holding_pct": emp["participacion_holding_pct"],
                    "tiene_socios": emp["tiene_socios"],
                    "unidad_medida": emp["unidad_medida"],
                    "base_inicial": int(base_ini),
                    "altas": int(altas),
                    "bajas": int(bajas),
                    "base_cierre": int(base_cierre),
                    "ticket_promedio_referencia": float(ticket_ref),
                    "headcount": int(hc),
                    "ingresos_netos": round(ingresos, 2),
                    "ingresos_intercompania": round(ingresos * emp["ic_pct"], 2),
                    "costos_directos": round(costos, 2),
                    "opex": round(opex, 2),
                    "depreciacion": round(depreciacion, 2),
                    "impuestos": round(impuestos, 2),
                    "capex": round(capex, 2),
                    "delta_capital_trabajo": round(delta_wc, 2),
                    "capital_invertido": round(capital, 2),
                    "gasto_holding_asignado": round(gasto_holding, 2),
                    "nota_censo": emp["nota_censo"],
                    "factor_anomalia": factor_anomalia,
                }
            )

            base_prev = base_cierre
            capital = max(0.0, capital + capex - depreciacion)

    return registros


REGISTROS: list[dict[str, Any]] = generar_registros()


if __name__ == "__main__":
    print(f"Empresas: {len(EMPRESAS)} | Registros: {len(REGISTROS)}")
    print("Por capa:", {c: sum(1 for e in EMPRESAS if e['capa'] == c) for c in range(1, 6)})
    print("Ingresos brutos último mes:", round(sum(r['ingresos_netos'] for r in REGISTROS if r['mes'] == '2026-11')))
    print("Orígenes:", {o: sum(1 for r in REGISTROS if r['origen_dato'] == o) for o in ORIGENES})
    print("Versiones:", {v: sum(1 for r in REGISTROS if r['version_cierre'] == v) for v in VERSIONES})
