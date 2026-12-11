"""Vista 2 · Matriz por Capas."""

from __future__ import annotations

from typing import Any

import reflex as rx

from components import detalle, tables, ui
from state import State


def _metrica(etiqueta: str, valor: Any, color: str = ui.NAVY) -> rx.Component:
    return rx.vstack(
        rx.text(etiqueta, font_size="7.5px", color=ui.MUTED, font_weight="700", letter_spacing="0.05em"),
        rx.text(valor, font_size="12px", color=color, font_weight="700"),
        spacing="0",
        align="start",
    )


def _layer_card(c: Any) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text(c["nombre"], font_size="10px", font_weight="800", color=c["capa_color"]),
                rx.spacer(),
                rx.text(c["empresas_fmt"], font_size="9px", color=ui.MUTED, font_weight="600"),
                width="100%",
                align="center",
            ),
            rx.text(c["titulo"], font_size="8px", color=ui.MUTED, line_height="1.3", min_height="21px"),
            rx.box(height="1px", bg=ui.BORDER, width="100%", margin="5px 0"),
            rx.hstack(
                _metrica("INGRESOS", c["ingresos_fmt"]),
                rx.spacer(),
                _metrica("MARGEN", c["margen_fmt"], c["margen_color"]),
                width="100%",
            ),
            rx.hstack(
                _metrica("ROIC", c["roic_fmt"], c["roic_color"]),
                rx.spacer(),
                _metrica("FCF", c["fcf_fmt"], c["fcf_color"]),
                width="100%",
            ),
            spacing="1",
            align="start",
            width="100%",
        ),
        bg="white",
        border=f"1px solid {ui.BORDER}",
        border_top_width="3px",
        border_top_style="solid",
        border_top_color=c["capa_color"],
        border_radius="9px",
        padding="11px 12px",
        flex="1 1 200px",
        min_height="132px",
    )


def page() -> rx.Component:
    return ui.shell(
        rx.vstack(
            ui.page_header(
                State.titulo_matriz,
                "Las 36 unidades identificadas en una matriz comparable. Semáforos de margen, caja, retorno, eficiencia y "
                "calidad del cierre; clic en “Ver” para abrir la ficha 360.",
                rx.hstack(ui.badge("5 CAPAS", "blue"), ui.badge("36 UNIDADES", "gray"), spacing="2"),
            ),
            ui.filter_bar(),
            rx.cond(State.hay_datos, rx.box(), ui.sin_datos_panel()),
            ui.ocultar_sin_datos(
                rx.hstack(
                    rx.foreach(State.resumen_capas, _layer_card),
                    spacing="2",
                    wrap="wrap",
                    width="100%",
                    align="stretch",
                    margin_bottom="16px",
                )
            ),
            ui.ocultar_sin_datos(
                rx.box(
                    ui.section_header(
                        "Matriz de desempeño por empresa",
                        "Agregado del periodo filtrado. Los importes están en USD y el ROIC se anualiza.",
                    ),
                    tables.matriz_table(),
                    width="100%",
                )
            ),
            ui.ocultar_sin_datos(
                rx.hstack(
                    rx.hstack(ui.dot(ui.GREEN, "6px"), rx.text("Verde: cumple umbral", font_size="8.5px", color=ui.MUTED), spacing="1"),
                    rx.hstack(ui.dot(ui.AMBER, "6px"), rx.text("Ámbar: zona de atención", font_size="8.5px", color=ui.MUTED), spacing="1"),
                    rx.hstack(ui.dot(ui.RED, "6px"), rx.text("Rojo: fuera de umbral", font_size="8.5px", color=ui.MUTED), spacing="1"),
                    rx.text(
                        "Umbrales: margen EBITDA ≥15% · ROIC ≥15% · FCF ≥0 · OPEX/Ingresos ≤35% · SLA ≤5 días.",
                        font_size="8px",
                        color=ui.MUTED,
                    ),
                    spacing="3",
                    wrap="wrap",
                    width="100%",
                    margin_top="10px",
                )
            ),
            detalle.detalle_dialog(),
            spacing="0",
            width="100%",
            align="start",
        )
    )
