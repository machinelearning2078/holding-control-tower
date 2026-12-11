"""Vista 4 · Censo, SLA de 5 días y calidad de datos."""

from __future__ import annotations

import reflex as rx

from components import detalle, tables, ui
from state import State


def _kpis() -> rx.Component:
    k = State.kpis_censo
    return ui.kpi_grid(
        [
            ui.kpi_card("UNIDADES EN CENSO", k["empresas_fmt"], "36 identificadas · 6 por conciliar", ui.BLUE, "building-2"),
            ui.kpi_card("SLA DE CIERRE", k["sla_fmt"], k["sla_detalle"], ui.GREEN, "clock"),
            ui.kpi_card("CIERRE DEFINITIVO", k["def_fmt"], k["def_detalle"], ui.BLUE, "shield-check"),
            ui.kpi_card("OBSERVACIONES", k["alertas_fmt"], k["alertas_detalle"], ui.RED, "triangle-alert"),
        ]
    )


def page() -> rx.Component:
    return ui.shell(
        rx.vstack(
            ui.page_header(
                State.titulo_censo,
                "36 unidades identificadas contra 42 registros contables: 6 razones sociales siguen sin conciliar "
                "con el listado de Finanzas. Se controla el cierre en 5 días hábiles, la versión de cada cifra y las excepciones.",
                rx.hstack(ui.badge("CENSO 36", "blue"), ui.badge("SLA 5 DÍAS", "green"), ui.badge("6 POR CONCILIAR", "gray"), spacing="2"),
            ),
            ui.filter_bar(mostrar_estado=True),
            rx.cond(State.hay_datos, rx.box(), ui.sin_datos_panel()),
            ui.ocultar_sin_datos(_kpis()),
            ui.ocultar_sin_datos(
            ui.responsive_grid(
                [
                    ui.chart_card(
                        "Fuentes heterogéneas",
                        "Distribución de registros por origen del dato. La convivencia ERP / SQL / Excel / Manual explica el SLA.",
                        State.fig_origen,
                    ),
                    ui.chart_card(
                        "SLA y versiones por capa",
                        "Verde: entrega ≤5 días hábiles. Azul: cierre definitivo. Ambos porcentajes sobre registros de la capa.",
                        State.fig_sla,
                    ),
                ],
                min_width="420px",
            )
            ),
            rx.box(height="16px"),
            ui.ocultar_sin_datos(
            rx.box(
                ui.section_header(
                    "Padrón y estado de cierre",
                    "Una fila por empresa. Día hábil y versión corresponden al último mes del periodo filtrado.",
                ),
                tables.censo_table(),
                width="100%",
            )
            ),
            rx.box(height="18px"),
            ui.ocultar_sin_datos(
            rx.box(
                ui.section_header(
                    "Bandeja de excepciones",
                    "Reglas: SLA >5 días · desviación físico-contable >15% · EBITDA >0 con FCF <0.",
                ),
                tables.alertas_table(),
                width="100%",
            )
            ),
            ui.ocultar_sin_datos(rx.hstack(
                rx.icon("info", size=13, color=ui.MUTED),
                rx.text(
                    "El SLA se mide en días hábiles del mes siguiente al corte. La meta es tener información "
                    "homologada y balances ajustados al cierre del quinto día hábil; toda excepción debe tener "
                    "responsable y fecha en el comité del miércoles.",
                    font_size="8.5px",
                    color=ui.MUTED,
                    line_height="1.5",
                ),
                spacing="2",
                align="start",
                margin_top="10px",
                width="100%",
            )),
            detalle.detalle_dialog(),
            spacing="0",
            width="100%",
            align="start",
        )
    )
