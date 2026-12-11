"""Constructores de figuras Plotly (sin dependencias del estado de Reflex)."""

from __future__ import annotations

from typing import Any

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from data_mock import CAPAS, MESES
from palette import CAPA_5, CHART_AMBER, CHART_BLUE, CHART_GRID, CHART_GREEN, CHART_HOVER, CHART_RED, CHART_TEXT, P400, P500, P700, TEAL
from validators import COSTO_CAPITAL_PCT

PALETAS = {
    "pal-1": {"bar": "#1E4E8C", "alt": "#0E7490"},
    "pal-2": {"bar": "#192BC2", "alt": "#449DD1"},
    "pal-3": {"bar": "#0F5257", "alt": "#C9A227"},
    "pal-4": {"bar": "#334155", "alt": "#0F766E"},
    "pal-5": {"bar": "#7B1E3B", "alt": "#C9A227"},
}
_C = dict(PALETAS["pal-1"])


def usar_paleta(nombre: str) -> None:
    """Fija los colores de las series segun la paleta elegida."""
    global _C
    _C = dict(PALETAS.get(nombre, PALETAS["pal-1"]))


SEMAFORO_COLOR = {"verde": CHART_GREEN, "ambar": CHART_AMBER, "rojo": CHART_RED}
MES_ORDEN = {m["label"]: i for i, m in enumerate(MESES)}
MES_CORTO = {m["label"]: m["corto"] for m in MESES}


def _layout(fig: go.Figure, height: int = 380, ytitle: str = "", xtitle: str = "") -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=55, r=12, t=45, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, 'Segoe UI', system-ui, sans-serif", size=14, color=CHART_TEXT),
        hoverlabel=dict(bgcolor=CHART_HOVER, font=dict(color="white", size=11), bordercolor=CHART_HOVER),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=15), bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(showgrid=False, zeroline=False, title=xtitle, tickfont=dict(size=15)),
        yaxis=dict(gridcolor=CHART_GRID, zeroline=False, title=ytitle, tickfont=dict(size=15)),
        bargap=0.32,
    )
    return fig


def vacia(mensaje: str = "Sin datos para los filtros seleccionados") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(
        text=mensaje,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font=dict(color=CHART_TEXT, size=12),
    )
    fig.update_layout(
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis_visible=False,
        yaxis_visible=False,
        margin=dict(l=10, r=10, t=10, b=10),
    )
    return fig


def burbuja(rows: list[dict[str, Any]]) -> go.Figure:
    """Facturación vs. ROIC; tamaño = EBITDA, color = capa."""
    if not rows:
        return vacia()
    sizes_raw = [max(abs(float(r["ebitda"])) / 1e6, 0.05) for r in rows]
    sizeref = 2.0 * max(sizes_raw) / (44.0**2)
    max_ingreso = max(float(r["ingresos"]) for r in rows)
    fig = go.Figure()
    for capa in range(1, 6):
        subset = [r for r in rows if int(r["capa"]) == capa]
        if not subset:
            continue
        fig.add_trace(
            go.Scatter(
                x=[float(r["ingresos"]) / 1e6 for r in subset],
                y=[float(r["roic_pct"]) for r in subset],
                mode="markers",
                name=f"Capa {capa}",
                marker=dict(
                    size=[max(abs(float(r["ebitda"])) / 1e6, 0.05) for r in subset],
                    sizemode="area",
                    sizeref=sizeref,
                    sizemin=5,
                    color=CAPAS[capa]["color"],
                    opacity=0.82,
                    line=dict(width=1, color="white"),
                ),
                customdata=[
                    [
                        r["empresa"],
                        float(r["ebitda"]) / 1e6,
                        float(r["margen_ebitda_pct"]),
                        float(r["fcf"]) / 1e6,
                        float(r["capital"]) / 1e6,
                        float(r["participacion_holding_pct"]),
                    ]
                    for r in subset
                ],
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Ingresos: $%{x:,.2f} M<br>"
                    "ROIC: %{y:.1f}%<br>"
                    "EBITDA: $%{customdata[1]:,.2f} M (%{customdata[2]:.1f}%)<br>"
                    "FCF: $%{customdata[3]:,.2f} M<br>"
                    "Capital: $%{customdata[4]:,.2f} M · Holding %{customdata[5]:.0f}%"
                    "<extra></extra>"
                ),
            )
        )
    top = rows[:6]
    fig.add_trace(
        go.Scatter(
            x=[float(r["ingresos"]) / 1e6 for r in top],
            y=[float(r["roic_pct"]) for r in top],
            mode="text",
            text=[(r["empresa"][:18] + "…") if len(r["empresa"]) > 18 else r["empresa"] for r in top],
            textposition="top center",
            textfont=dict(size=10, color=CHART_TEXT),
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig.add_hline(
        y=COSTO_CAPITAL_PCT,
        line_dash="dot",
        line_color="#94A3B8",
        annotation_text=f"Costo de capital {COSTO_CAPITAL_PCT:.0f}%",
        annotation_position="bottom right",
        annotation_font=dict(size=12, color=CHART_TEXT),
    )
    y_min = max(-35.0, min(-12.0, min(float(r["roic_pct"]) for r in rows) - 4))
    y_max = max(55.0, max(float(r["roic_pct"]) for r in rows) + 12)
    fig.update_xaxes(ticksuffix=" M", range=[0, max_ingreso / 1e6 * 1.10])
    fig.update_yaxes(ticksuffix="%", range=[y_min, min(y_max, 90)])
    fig = _layout(fig, height=430, xtitle="Ingresos netos (USD M)", ytitle="ROIC anualizado (%)")
    fig.update_layout(
        margin=dict(l=62, r=12, t=58, b=48),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, font=dict(size=9)),
    )
    return fig


def tendencia(rows: list[dict[str, Any]]) -> go.Figure:
    """Ingresos y margen EBITDA por mes."""
    if not rows:
        return vacia()
    agrupado: dict[str, dict[str, float]] = {}
    for r in rows:
        mes = r["mes_label"]
        acc = agrupado.setdefault(mes, {"ingresos": 0.0, "ebitda": 0.0})
        acc["ingresos"] += float(r["ingresos_netos"]) - float(r["ingresos_intercompania"])
        acc["ebitda"] += float(r["ebitda_consolidado"])
    labels = sorted(agrupado, key=lambda m: MES_ORDEN.get(m, 0))
    ingresos = [agrupado[m]["ingresos"] / 1e6 for m in labels]
    margenes = [
        agrupado[m]["ebitda"] / agrupado[m]["ingresos"] * 100 if agrupado[m]["ingresos"] else 0
        for m in labels
    ]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=[MES_CORTO.get(m, m) for m in labels],
            y=ingresos,
            name="Ingresos netos",
            marker_color=_C["bar"],
            marker_line_width=0,
            text=[f"${v:,.1f}M" for v in ingresos],
            textposition="outside",
            textfont=dict(size=12, color=CHART_TEXT),
            cliponaxis=False,
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[MES_CORTO.get(m, m) for m in labels],
            y=margenes,
            name="Margen EBITDA",
            mode="lines+markers",
            yaxis="y2",
            line=dict(color=CHART_GREEN, width=2.5),
            marker=dict(size=6, color=CHART_GREEN),
            hovertemplate="Margen EBITDA: %{y:.1f}%<extra></extra>",
        )
    )
    fig.update_layout(
        yaxis2=dict(
            overlaying="y",
            side="right",
            showgrid=False,
            ticksuffix="%",
            range=[0, max(max(margenes) * 1.45, 30)],
            tickfont=dict(size=10, color=CHART_GREEN),
            title=dict(text="Margen (%)", font=dict(size=10, color=CHART_GREEN)),
        ),
        showlegend=True,
    )
    fig = _layout(fig, height=430, ytitle="Ingresos (USD M)")
    fig.update_layout(
        yaxis=dict(ticksuffix=" M", range=[0, max(ingresos) * 1.25]),
        margin=dict(l=62, r=18, t=45, b=48),
    )
    return fig


def opex(rows: list[dict[str, Any]]) -> go.Figure:
    """Top 15 empresas por OPEX / Ingresos."""
    subset = [r for r in rows if float(r["ingresos"]) > 0]
    if not subset:
        return vacia()
    subset = sorted(subset, key=lambda r: -float(r["opex_ingresos_pct"]))[:15]
    subset = list(reversed(subset))
    nombres = [r["empresa"] if len(r["empresa"]) <= 22 else r["empresa"][:20] + "…" for r in subset]
    valores = [float(r["opex_ingresos_pct"]) for r in subset]
    fig = go.Figure(
        go.Bar(
            x=valores,
            y=nombres,
            orientation="h",
            marker_color=_C["bar"],
            marker_line_width=0,
            text=[f"{v:.1f}%" for v in valores],
            textposition="outside",
            textfont=dict(size=12, color=CHART_TEXT),
            cliponaxis=False,
            hovertemplate="<b>%{y}</b><br>OPEX / Ingresos: %{x:.1f}%<extra></extra>",
        )
    )
    for umbral, color, etiqueta in ((35, CHART_AMBER, "Umbral 35%"), (55, CHART_RED, "55%")):
        fig.add_vline(
            x=umbral,
            line_dash="dot",
            line_width=1.2,
            line_color=color,
            annotation_text=etiqueta,
            annotation_position="top",
            annotation_font=dict(size=8, color=color),
        )
    fig.update_xaxes(ticksuffix="%", range=[0, max(valores) * 1.22])
    fig.update_yaxes(tickfont=dict(size=9))
    fig = _layout(fig, height=420, xtitle="OPEX / Ingresos (%)")
    fig.update_layout(margin=dict(l=155, r=18, t=42, b=50))
    return fig


def productividad(rows: list[dict[str, Any]]) -> go.Figure:
    """Top 15 por ingreso anualizado por empleado."""
    subset = [r for r in rows if int(r["headcount"]) > 0 and float(r["ingresos"]) > 0]
    if not subset:
        return vacia()
    subset = sorted(subset, key=lambda r: -float(r["ingreso_por_empleado"]))[:15]
    subset = list(reversed(subset))
    nombres = [r["empresa"] if len(r["empresa"]) <= 22 else r["empresa"][:20] + "…" for r in subset]
    valores = [float(r["ingreso_por_empleado"]) / 1000 for r in subset]
    colores = [_C["bar"] for r in subset]
    fig = go.Figure(
        go.Bar(
            x=valores,
            y=nombres,
            orientation="h",
            marker_color=colores,
            marker_line_width=0,
            text=[f"${v:,.0f}K" for v in valores],
            textposition="outside",
            textfont=dict(size=12, color=CHART_TEXT),
            cliponaxis=False,
            customdata=[[int(r["headcount"]), float(r["margen_ebitda_pct"])] for r in subset],
            hovertemplate=(
                "<b>%{y}</b><br>Ingreso/empleado: $%{x:,.0f}K anual<br>"
                "Headcount: %{customdata[0]:,}<br>Margen EBITDA: %{customdata[1]:.1f}%<extra></extra>"
            ),
        )
    )
    fig.update_xaxes(ticksuffix=" K", tickprefix="$", range=[0, max(valores) * 1.22])
    fig.update_yaxes(tickfont=dict(size=9))
    fig = _layout(fig, height=420, xtitle="Ingreso anualizado por empleado (USD K)")
    fig.update_layout(margin=dict(l=155, r=18, t=30, b=50))
    return fig


def origen(rows: list[dict[str, Any]]) -> go.Figure:
    """Distribución de registros por fuente de dato."""
    if not rows:
        return vacia()
    conteo: dict[str, int] = {}
    for r in rows:
        conteo[r["origen_dato"]] = conteo.get(r["origen_dato"], 0) + 1
    orden = ["ERP / SAEPLUS", "BD SQL", "Plantilla Excel", "Manual"]
    labels = [o for o in orden if o in conteo]
    values = [conteo[o] for o in labels]
    colores = {"ERP / SAEPLUS": P700, "BD SQL": P500, "Plantilla Excel": P400, "Manual": CAPA_5}
    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            hole=0.62,
            marker=dict(colors=[colores.get(o, CAPA_5) for o in labels], line=dict(color="white", width=2)),
            textinfo="percent",
            textfont=dict(size=10, color="white"),
            hovertemplate="<b>%{label}</b><br>%{value} registros (%{percent})<extra></extra>",
            sort=False,
        )
    )
    fig.add_annotation(
        text=f"<b>{sum(values)}</b><br><span style='font-size:9px'>registros</span>",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=15, color=CHART_TEXT),
    )
    fig.update_layout(showlegend=True, legend=dict(orientation="v", x=1.0, y=0.5, font=dict(size=9)))
    return _layout(fig, height=320)


def sla_capa(rows: list[dict[str, Any]]) -> go.Figure:
    """Cumplimiento SLA y proporción de cierre definitivo por capa."""
    if not rows:
        return vacia()
    datos: dict[int, dict[str, float]] = {}
    for r in rows:
        capa = int(r["capa"])
        d = datos.setdefault(capa, {"n": 0, "sla": 0, "def": 0})
        d["n"] += 1
        d["sla"] += 1 if r["cumple_sla"] else 0
        d["def"] += 1 if r["version_cierre"] == "Definitivo" else 0
    caps = sorted(datos)
    sla_pct = [datos[c]["sla"] / datos[c]["n"] * 100 for c in caps]
    def_pct = [datos[c]["def"] / datos[c]["n"] * 100 for c in caps]
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=[f"Capa {c}" for c in caps],
            y=sla_pct,
            name="SLA ≤ 5 días",
            marker_color=_C["alt"],
            text=[f"{v:.0f}%" for v in sla_pct],
            textposition="outside",
            textfont=dict(size=12, color=CHART_TEXT),
        )
    )
    fig.add_trace(
        go.Bar(
            x=[f"Capa {c}" for c in caps],
            y=def_pct,
            name="Versión definitiva",
            marker_color=_C["bar"],
            text=[f"{v:.0f}%" for v in def_pct],
            textposition="outside",
            textfont=dict(size=12, color=CHART_TEXT),
        )
    )
    fig.update_yaxes(ticksuffix="%", range=[0, 112])
    return _layout(fig, height=320, ytitle="% de registros")


def seguros(rows: list[dict[str, Any]]) -> go.Figure:
    """Evolución mensual de Seguros La Internacional vs. Canal Alterno."""
    if not rows:
        return vacia()
    series: dict[str, dict[str, float]] = {}
    for r in rows:
        if r["empresa_id"] not in {"E03", "E04"}:
            continue
        mes = r["mes_label"]
        series.setdefault(mes, {"E03": 0.0, "E04": 0.0})
        series[mes][r["empresa_id"]] += float(r["ingresos_netos"]) / 1e6
    if not series:
        return vacia("El caso Seguros vs. Canal Alterno no está en los filtros actuales")
    labels = sorted(series, key=lambda m: MES_ORDEN.get(m, 0))
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=[MES_CORTO.get(m, m) for m in labels],
            y=[series[m]["E03"] for m in labels],
            name="Seguros La Internacional",
            marker_color=_C["bar"],
            text=[f"${series[m]['E03']:,.2f}M" for m in labels],
            textposition="outside",
            textfont=dict(size=11, color=CHART_TEXT),
        )
    )
    fig.add_trace(
        go.Bar(
            x=[MES_CORTO.get(m, m) for m in labels],
            y=[series[m]["E04"] for m in labels],
            name="Canal Alterno",
            marker_color=TEAL,
            text=[f"${series[m]['E04']:,.2f}M" for m in labels],
            textposition="outside",
            textfont=dict(size=11, color=CHART_TEXT),
        )
    )
    fig.update_yaxes(ticksuffix=" M", range=[0, max(max(s["E03"], s["E04"]) for s in series.values()) * 1.25])
    return _layout(fig, height=310, ytitle="Ingresos (USD M)")


def detalle(rows: list[dict[str, Any]]) -> go.Figure:
    """Evolución mensual física vs. financiera de una empresa."""
    if not rows:
        return vacia()
    labels = [MES_CORTO.get(r["mes_label"], r["mes_label"]) for r in rows]
    ingresos = [float(r["ingresos_netos"]) / 1e6 for r in rows]
    proyeccion = [float(r["proyeccion_fisica"]) / 1e6 for r in rows]
    tiene_fisico = any(float(r["base_cierre"]) > 0 for r in rows)
    if tiene_fisico:
        baja = [float(r["base_cierre"]) for r in rows]
        etiqueta_baja = "Base física (unidades)"
    else:
        baja = [int(r["headcount"]) for r in rows]
        etiqueta_baja = "Headcount"
    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.66, 0.34],
        vertical_spacing=0.10,
        specs=[[{"secondary_y": False}], [{"secondary_y": False}]],
    )
    fig.add_trace(
        go.Bar(
            x=labels,
            y=ingresos,
            name="Ingresos reportados",
            marker_color=_C["bar"],
            text=[f"${v:,.2f}M" for v in ingresos],
            textposition="outside",
            textfont=dict(size=11, color=CHART_TEXT),
            cliponaxis=False,
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=proyeccion,
            name="Proyección física × ticket",
            mode="lines+markers",
            line=dict(color=CHART_AMBER, width=2, dash="dot"),
            marker=dict(size=5, color=CHART_AMBER),
            hovertemplate="Proyección: $%{y:,.2f} M<extra></extra>",
        ),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Scatter(
            x=labels,
            y=baja,
            name=etiqueta_baja,
            mode="lines+markers",
            line=dict(color=TEAL, width=2),
            marker=dict(size=6, color=TEAL),
            fill="tozeroy",
            fillcolor="rgba(14, 116, 144, 0.10)",
            hovertemplate="%{y:,.0f}<extra></extra>",
        ),
        row=2,
        col=1,
    )
    fig.update_yaxes(ticksuffix=" M", range=[0, max(ingresos + proyeccion) * 1.22], row=1, col=1)
    fig.update_yaxes(row=2, col=1, showgrid=False)
    fig.update_xaxes(showgrid=False, row=2, col=1)
    fig.update_layout(height=400, bargap=0.35, showlegend=True)
    return _layout(fig, height=400, ytitle="")


def cascada(rows: list[dict[str, Any]]) -> go.Figure:
    """Cascada de caja: de la facturacion al flujo libre."""
    if not rows:
        return vacia()

    def total(campo: str) -> float:
        return sum(float(r[campo]) for r in rows)

    ingresos = total("ingresos_netos")
    costos = total("costos_directos")
    opex = total("opex")
    ebitda = total("ebitda")
    capex = total("capex")
    wc = total("delta_capital_trabajo")
    fcf = total("fcf")

    fig = go.Figure(
        go.Waterfall(
            orientation="v",
            measure=["relative", "relative", "relative", "total", "relative", "relative", "total"],
            x=["Ingresos", "Costos", "OPEX", "EBITDA", "CAPEX", "Δ C. trabajo", "Caja libre"],
            y=[ingresos, -costos, -opex, ebitda, -capex, -wc, fcf],
            text=[f"${v / 1e6:,.1f}M" for v in [ingresos, -costos, -opex, ebitda, -capex, -wc, fcf]],
            textposition="outside",
            textfont=dict(size=12, color=CHART_TEXT),
            connector=dict(line=dict(color=CHART_GRID, width=1)),
            increasing=dict(marker=dict(color=CHART_BLUE)),
            decreasing=dict(marker=dict(color="#C2410C")),
            totals=dict(marker=dict(color="#0B2A4A")),
        )
    )
    return _layout(fig, height=420, ytitle="USD M")
