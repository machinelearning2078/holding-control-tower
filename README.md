# Holding Control Tower — Simulación Ecosistema 360

Dashboard ejecutivo en **Reflex + Plotly** para demostrar cómo se evalúa el Holding como un solo ecosistema: **36 unidades identificadas**, **5 capas estratégicas** y **6 meses** de información simulada (jun–nov 2026). Acompaña al *Manual de Métricas, Censo y Gobernanza de Datos*.

## Qué demuestra

- **Pulso del Ecosistema (CEO):** facturación consolidada, EBITDA, margen, FCF y ROIC ponderado; burbuja de facturación vs. ROIC (tamaño = EBITDA, color = capa) para separar "facturar mucho" de "generar retorno".
- **Matriz por Capas:** filtros por mes, capa, división, origen de dato y socios terceros; tabla con semáforos; modal 360 con evolución mensual física vs. financiera y trazabilidad del cierre.
- **Eficiencia y Socios:** OPEX/Ingresos, ingreso por empleado, EBITDA atribuible, carga corporativa y caso desagregado **Seguros La Internacional vs. Canal Alterno de Seguros**.
- **Censo y Calidad:** padrón de 36 unidades identificadas, SLA de 5 días hábiles, versiones de cierre y bandeja de excepciones (SLA, inconsistencia físico-contable, caja vs. utilidad).

## Requisitos

- Python 3.11–3.13
- Node.js 20+ (Reflex lo usa para compilar el frontend)
- `reflex==0.11.0` y `plotly>=6,<7` (ver `requirements.txt`)

## Verlo en dos minutos (Windows)

El puerto 3000 puede estar ocupado por otro tablero. Este proyecto usa **3006/8006** para no chocar:

```powershell
cd C:\Users\ririvas\Documents\deepseek-harness\default-workspace\holding_control_tower
powershell -ExecutionPolicy Bypass -File .\run_local.ps1
```

Abrir **http://localhost:3006**. El script antepone Node 24, usa npm y reutiliza el entorno `.venv` del workspace. También se puede ejecutar `run_local.bat` con doble clic.

## Ejecutar

Desde esta carpeta (`holding_control_tower/`):

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python -m reflex run
```

Abrir **http://localhost:3000**. El backend queda en `http://localhost:8000`.

Si el puerto 3000 está ocupado:

```powershell
python -m reflex run --frontend-port 3001 --backend-port 8001
```

En macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
reflex run
```

> La primera ejecución descarga dependencias del frontend y puede tardar unos minutos. Las siguientes son mucho más rápidas. El dataset es determinista: no cambia entre ejecuciones.

## Estructura

```
holding_control_tower/
├── rxconfig.py              # Configuración de Reflex (tema Radix, puertos, plugins)
├── app_main.py              # Punto de entrada y registro de las 4 rutas
├── data_mock.py             # Padrón de 36 unidades identificadas + generación de 216 registros
├── validators.py            # Fórmulas, semáforos y reglas de validación
├── state.py                 # Estado reactivo, filtros, KPIs, tablas y figuras
├── formatting.py            # Formato USD / % / números
├── palette.py               # Paleta corporativa única (navy / azul / cielo + semáforos)
├── components/
│   ├── ui.py                # Shell, sidebar, filtros, tarjetas, badges
│   ├── charts.py            # Constructores Plotly
│   ├── tables.py            # Tablas de matriz, censo, eficiencia y detalle
│   └── detalle.py           # Modal 360 de empresa
├── pages/
│   ├── pulso.py             # Ruta /
│   ├── matriz.py            # Ruta /matriz
│   ├── eficiencia.py        # Ruta /eficiencia
│   └── censo.py             # Ruta /censo
├── tests/
│   └── test_simulation.py   # Pruebas de integridad y fórmulas
└── requirements.txt
```

## Modelo de datos

Cada registro mensual (empresa-mes) contiene:

- **Gobierno del dato:** `origen_dato` (`ERP / SAEPLUS`, `BD SQL`, `Plantilla Excel`, `Manual`), `version_cierre` (`Preliminar`, `Ajustado`, `Definitivo`), `dia_habil_entrega` (1–12), `participacion_holding_pct`, `tiene_socios`.
- **Variables físicas:** `base_inicial`, `altas`, `bajas`, `base_cierre`, `unidad_medida`, `ticket_promedio_referencia`, `headcount`.
- **Variables financieras:** `ingresos_netos`, `ingresos_intercompania`, `costos_directos`, `opex`, `depreciacion`, `impuestos`, `capex`, `delta_capital_trabajo`, `capital_invertido`.
- **Gobierno corporativo:** `gasto_holding_asignado`, `nota_censo`.

El estado calcula, entre otras: EBITDA, margen EBITDA, FCF, NOPAT, ROIC anualizado, churn, OPEX/Ingresos, ingreso por empleado, desviación físico-contable, EBITDA atribuible y EBITDA consolidado neto de margen intercompañía.

## Reglas de validación

1. **SLA de cierre:** `dia_habil_entrega <= 5`.
2. **Inconsistencia físico-contable:** `|ingresos / (base_cierre × ticket) − 1| > 15 %`.
3. **Caja vs. utilidad:** `EBITDA > 0` y `FCF < 0`.

Las alertas se priorizan por severidad e impacto y se muestran en la vista de Censo y en el modal de cada empresa.

## Filtros y comportamiento

- Los filtros son globales y acumulativos (mes, capa, división, origen, socios, estado en Censo).
- Las tablas se agregan por empresa en el periodo filtrado; el modal siempre muestra los 6 meses completos.
- Los KPIs del ecosistema eliminan ingresos y margen intercompañía; las tablas por empresa muestran la lectura standalone.
- Los títulos de cada vista se actualizan con el contexto activo.

## Pruebas

```powershell
python -m unittest discover -s tests -v
```

Verifican: 36 unidades identificadas, 5 capas, 216 registros, fórmulas exactas, reglas de validación, agregaciones y determinismo.

## Personalización

- **Datos:** `data_mock.py` (padrón, parámetros por empresa, semilla). Si cambia la semilla o los parámetros, actualice las cifras del manual o regenere el DOCX con `docs/build_manual.py`.
- **Umbrales:** `validators.py` (`UMBRALES`, `LIMITE_SLA_DIAS`, `UMBRAL_DESVIACION_FISICO_PCT`).
- **Marca y colores:** `palette.py` (tokens únicos: azul marino, azul tarjeta, acento cielo y semáforos), `components/ui.py` y `components/charts.py`.
- **Nuevas vistas:** crear `pages/mi_vista.py`, registrarla en `app_main.py` y añadir el enlace en `components/ui.py`.

## Notas técnicas

- El proyecto usa `app_module_import="app_main"` en `rxconfig.py` para mantener los módulos en la raíz de la carpeta (estructura solicitada) con Reflex 0.11.
- Plotly se renderiza con `rx.plotly`; las figuras se construyen en `components/charts.py` y se exponen como variables calculadas del `State`.
- No requiere base de datos ni servicios externos: todo el dataset vive en memoria.
- Si `reflex` no se reconoce en PowerShell, use `python -m reflex ...` o reactive el entorno virtual.

## Solución de problemas

| Síntoma | Causa probable | Solución |
|---|---|---|
| `ModuleNotFoundError: reflex` | Entorno virtual no activado | Active `.venv` e instale `requirements.txt` |
| Puerto 3000/8000 ocupado | Otro proceso | Use `--frontend-port` y `--backend-port` |
| Falla la compilación del frontend | Node desactualizado o sin permisos | Node 20+; ejecute desde una carpeta con permisos |
| La página carga sin estilos | Build del frontend incompleto | Detenga, borre `.web` y vuelva a `reflex run` |
| Las cifras no coinciden con el manual | Se cambió la semilla/parámetros | Regenere el manual con `python docs/build_manual.py` desde la raíz del entregable |

