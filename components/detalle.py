"""Modal de detalle 360 de una empresa."""

from __future__ import annotations

from typing import Any

import reflex as rx

from components import tables
from components.ui import AMBER, BORDER, GREEN, MUTED, NAVY, RED, SLATE, badge, dot
from state import State


def _mini_kpi(k: Any) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text(k["label"], font_size="8px", color=MUTED, font_weight="700", letter_spacing="0.05em"),
            rx.text(k["valor"], font_size="17px", font_weight="750", color=k["color"], line_height="1.2"),
            spacing="1",
            align="start",
        ),
        bg="var(--surface)",
        border=f"1px solid {BORDER}",
        border_radius="8px",
        padding="10px 12px",
        flex="1 1 120px",
        min_width="118px",
    )


def _alerta(a: Any) -> rx.Component:
    return rx.hstack(
        dot(rx.cond(a["severidad"] == "Alta", RED, AMBER), "6px"),
        rx.badge(a["severidad"], color_scheme=a["color"], variant="soft", size="1", radius="full"),
        rx.text(a["tipo"], font_size="9px", font_weight="650", color=NAVY, white_space="nowrap"),
        rx.text(a["detalle"], font_size="8.5px", color=SLATE, line_height="1.4"),
        spacing="2",
        align="start",
        width="100%",
        padding="7px 0",
        border_bottom=f"1px solid {BORDER}",
    )


def detalle_dialog() -> rx.Component:
    return rx.dialog.root(
        rx.dialog.content(
            rx.vstack(
                rx.hstack(
                    rx.vstack(
                        rx.text(
                            "FICHA 360 · DETALLE DE EMPRESA",
                            font_size="8px",
                            color=MUTED,
                            font_weight="750",
                            letter_spacing="0.12em",
                        ),
                        rx.heading(
                            State.detalle_info["empresa"],
                            font_size="22px",
                            font_weight="750",
                            color=NAVY,
                            letter_spacing="-0.02em",
                        ),
                        rx.hstack(
                            rx.badge(State.detalle_info["capa"], color_scheme="gray", variant="soft", size="1", radius="full"),
                            rx.badge(
                                State.detalle_info["estado"],
                                color_scheme=State.detalle_info["estado_color"],
                                variant="soft",
                                size="1",
                                radius="full",
                            ),
                            rx.badge(
                                State.detalle_info["holding_label"],
                                color_scheme="blue",
                                variant="soft",
                                size="1",
                                radius="full",
                            ),
                            rx.badge(
                                State.detalle_info["socios_label"],
                                color_scheme="amber",
                                variant="soft",
                                size="1",
                                radius="full",
                            ),
                            spacing="2",
                            wrap="wrap",
                        ),
                        spacing="1",
                        align="start",
                    ),
                    rx.spacer(),
                    rx.dialog.close(
                        rx.button(
                            rx.icon("x", size=15),
                            variant="ghost",
                            color_scheme="gray",
                            size="2",
                            on_click=State.cerrar_detalle(False),
                        )
                    ),
                    width="100%",
                    align="start",
                ),
                rx.text(State.detalle_info["sector"], font_size="10px", color=MUTED, margin_top="-6px"),
                rx.hstack(rx.foreach(State.detalle_kpis, _mini_kpi), spacing="2", wrap="wrap", width="100%"),
                rx.box(
                    rx.hstack(
                        rx.text("EVOLUCIÓN MENSUAL · FÍSICO VS. FINANCIERO", font_size="8px", color=MUTED, font_weight="750", letter_spacing="0.1em"),
                        rx.spacer(),
                        rx.text(State.detalle_info["unidad"], font_size="8px", color=MUTED),
                        width="100%",
                        margin_bottom="6px",
                    ),
                    rx.plotly(
                        data=State.fig_detalle,
                        config={"displayModeBar": False, "responsive": True, "displaylogo": False},
                        use_resize_handler=True,
                        style={"width": "100%"},
                    ),
                    bg="var(--surface)",
                    border=f"1px solid {BORDER}",
                    border_radius="10px",
                    padding="12px",
                    width="100%",
                ),
                rx.box(
                    rx.text(
                        "TRAZABILIDAD DEL CIERRE · 6 MESES",
                        font_size="8px",
                        color=MUTED,
                        font_weight="750",
                        letter_spacing="0.1em",
                        margin_bottom="6px",
                    ),
                    tables.detalle_table(State.detalle_tabla),
                    width="100%",
                ),
                rx.box(
                    rx.text(
                        "ESTADO DE RESULTADOS · PERIODO SIMULADO",
                        font_size="10px",
                        color=MUTED,
                        font_weight="750",
                        letter_spacing="0.08em",
                        margin_bottom="6px",
                    ),
                    tables.pyl_table(State.detalle_pyl),
                    width="100%",
                ),
                rx.box(
                    rx.text(
                        "FUENTE SIMULADA · TRAZABILIDAD DEL DATO",
                        font_size="10px",
                        color=MUTED,
                        font_weight="750",
                        letter_spacing="0.08em",
                        margin_bottom="6px",
                    ),
                    tables.fuente_table(State.detalle_fuente),
                    width="100%",
                ),
                rx.cond(
                    State.detalle_n_alertas > 0,
                    rx.box(
                        rx.text(
                            "OBSERVACIONES ABIERTAS · ",
                            State.detalle_n_alertas,
                            font_size="8px",
                            color=RED,
                            font_weight="750",
                            letter_spacing="0.1em",
                            margin_bottom="4px",
                        ),
                        rx.vstack(rx.foreach(State.detalle_alertas, _alerta), spacing="0", width="100%"),
                        bg="var(--surface)",
                        border=f"1px solid {BORDER}",
                        border_radius="10px",
                        padding="12px 14px",
                        width="100%",
                    ),
                    rx.box(),
                ),
                rx.box(
                    rx.hstack(
                        rx.icon("info", size=13, color=MUTED),
                        rx.text(State.detalle_info["nota"], font_size="8.5px", color=MUTED, line_height="1.5"),
                        spacing="2",
                        align="start",
                    ),
                    bg="var(--surface-2)",
                    border_radius="8px",
                    padding="9px 11px",
                    width="100%",
                ),
                spacing="3",
                width="100%",
                align="start",
            ),
            style={
                "max_width": "1040px",
                "width": "94vw",
                "max_height": "92vh",
                "overflow_y": "auto",
                "background": "var(--bg)",
                "border_radius": "16px",
                "padding": "22px",
            },
        ),
        open=State.detalle_abierto,
        on_open_change=State.cerrar_detalle,
    )

