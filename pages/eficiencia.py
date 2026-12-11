"""Vista 3 · Eficiencia, Sinergias y Socios."""

from __future__ import annotations

from typing import Any

import reflex as rx

from components import detalle, tables, ui
from state import State


def _kpis() -> rx.Component:
    k = State.kpis_eficiencia
    return ui.kpi_grid(
        [
            ui.kpi_card("OPEX / INGRESOS", k["opex_fmt"], "Consolidado del periodo · umbral 35%", ui.AMBER, "percent"),
            ui.kpi_card(
                "INGRESO POR EMPLEADO",
                k["productividad_fmt"],
                k["productividad_detalle"],
                ui.BLUE,
                "users",
            ),
            ui.kpi_card(
                "EBITDA ATRIBUIBLE AL HOLDING",
                k["atribuible_fmt"],
                k["atribuible_detalle"],
                ui.GREEN,
                "building-2",
            ),
            ui.kpi_card(
                "EMPRESAS CON SOCIOS",
                k["socios_fmt"],
                k["socios_detalle"],
                ui.PURPLE,
                "handshake",
            ),
        ]
    )


def _linea(etiqueta: str, valor: Any, color: str = ui.NAVY) -> rx.Component:
    return rx.hstack(
        rx.text(etiqueta, font_size="8.5px", color=ui.MUTED),
        rx.spacer(),
        rx.text(valor, font_size="10px", color=color, font_weight="700"),
        width="100%",
        padding="5px 0",
        border_bottom=f"1px solid {ui.BORDER}",
    )


def _card_seguro(titulo: str, subtitulo: str, color: str, prefijo: str, data: Any) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.box(width="4px", height="30px", border_radius="full", bg=color),
                rx.vstack(
                    rx.text(titulo, font_size="11px", font_weight="750", color=ui.NAVY),
                    rx.text(subtitulo, font_size="8px", color=ui.MUTED),
                    spacing="0",
                    align="start",
                ),
                spacing="2",
                align="center",
            ),
            rx.box(height="1px", bg=ui.BORDER, width="100%", margin="4px 0"),
            _linea("Ingresos del periodo", data[f"{prefijo}_ingresos"]),
            _linea("EBITDA", data[f"{prefijo}_ebitda"]),
            _linea("Margen EBITDA", data[f"{prefijo}_margen"], color),
            _linea("ROIC anualizado", data[f"{prefijo}_roic"], color),
            _linea("OPEX / Ingresos", data[f"{prefijo}_opex"]),
            _linea("Pólizas / base", data[f"{prefijo}_polizas"]),
            _linea("Headcount", data[f"{prefijo}_headcount"]),
            spacing="1",
            align="start",
            width="100%",
        ),
        bg="white",
        border=f"1px solid {ui.BORDER}",
        border_radius="10px",
        padding="14px",
        flex="1 1 260px",
    )


def page() -> rx.Component:
    return ui.shell(
        rx.vstack(
            ui.page_header(
                State.titulo_eficiencia,
                "Dónde se consume el OPEX, cuánto produce cada colaborador y qué EBITDA queda para el Holding. "
                "La separación de La Internacional y el Canal Alterno sigue como acción pendiente del Comité.",
                rx.hstack(ui.badge("SINERGIAS", "blue"), ui.badge("SOCIOS", "amber"), spacing="2"),
            ),
            ui.filter_bar(),
            rx.cond(State.hay_datos, rx.box(), ui.sin_datos_panel()),
            ui.ocultar_sin_datos(_kpis()),
            ui.ocultar_sin_datos(
                ui.responsive_grid(
                    [
                        ui.chart_card(
                            "OPEX sobre ingresos",
                            "Top 15 empresas por OPEX/Ingresos. Líneas punteadas: umbral 35% y 55%.",
                            State.fig_opex,
                        ),
                        ui.chart_card(
                            "Productividad por colaborador",
                            "Ingreso anualizado por empleado (USD K). El color indica la capa.",
                            State.fig_productividad,
                        ),
                    ],
                    min_width="440px",
                )
            ),
            ui.ocultar_sin_datos(
            rx.box(
                ui.section_header(
                    "Detalle por unidad",
                    "OPEX, productividad, margen y EBITDA atribuible al Holding.",
                ),
                tables.eficiencia_table(),
                width="100%",
            )
            ),
            ui.ocultar_sin_datos(rx.text(
                "Gobierno con socios: la participación y la equidad en gastos deben validarse con Finanzas "
                "antes de usarse para decisiones. Las cifras de esta vista son simuladas.",
                font_size="10px",
                color=ui.MUTED,
                margin_top="8px",
            )),
            detalle.detalle_dialog(),
            spacing="0",
            width="100%",
            align="start",
        )
    )
