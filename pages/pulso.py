"""Portada narrativa en cuatro láminas con botones."""

from __future__ import annotations

import reflex as rx

from components import detalle, tables, ui
from pages.matriz import _layer_card
from state import State

TRIGGER = {
    "font_size": "16px",
    "font_weight": "600",
    "padding": "12px 22px",
    "border_radius": "10px",
    "color": "var(--muted)",
    "_hover": {"color": "var(--text)"},
}


def _hero() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.text(
                "RESULTADOS CONSOLIDADOS · 36 UNIDADES · 5 CAPAS",
                font_size="13px",
                color="#9FC3DF",
                letter_spacing="0.18em",
                font_weight="700",
            ),
            rx.heading(
                "Comité de Holding · Cierre enero 2027",
                font_size="46px",
                color="white",
                font_weight="700",
                letter_spacing="-0.03em",
                line_height="1.1",
            ),
            rx.text(
                "Resultados consolidados de las 36 unidades identificadas: facturación, rentabilidad, "
                "capital invertido y calidad del cierre. Período junio–noviembre 2026.",
                font_size="17px",
                color="#C6DAEA",
                max_width="900px",
                line_height="1.5",
            ),
            spacing="2",
            align="start",
            width="100%",
        ),
        class_name="hero-band",
        border_radius="18px",
        padding="32px 36px",
        width="100%",
        margin_bottom="16px",
    )


def _ticker() -> rx.Component:
    k = State.kpis_pulso
    items = [
        ("FACTURACIÓN", k["ingresos_fmt"], "#9FD0F5"),
        ("EBITDA", k["ebitda_fmt"], "#7BE3A6"),
        ("FLUJO DE CAJA LIBRE", k["fcf_fmt"], "#FFD08A"),
        ("ROIC", k["roic_fmt"], "#9FD0F5"),
        ("CAPITAL INVERTIDO", "$80.745.961", "#C6DAEA"),
        ("SLA DE CIERRE", "48,6%", "#7BE3A6"),
    ]
    fila = rx.hstack(
        *[
            rx.hstack(
                rx.text(etiqueta, font_size="13px", color="#8FA6BC", font_weight="700", letter_spacing="0.10em"),
                rx.text(valor, font_size="21px", color=color, font_weight="700"),
                rx.text("●", font_size="9px", color="#3D5A78", margin_left="26px"),
                spacing="2",
                align="center",
            )
            for etiqueta, valor, color in items
        ],
        spacing="0",
        align="center",
    )
    return rx.box(
        rx.hstack(fila, fila, spacing="0", align="center", class_name="ticker-track"),
        background="linear-gradient(120deg, #071a3a 0%, #0b3fa8 55%, #0e7490 100%)",
        border_radius="12px",
        padding="12px 0",
        margin_bottom="16px",
        overflow="hidden",
        width="100%",
    )


def _cinta() -> rx.Component:
    def item(c):
        return rx.hstack(
            rx.text(c["indicador"], font_size="12px", color="#8FA6BC", font_weight="700", letter_spacing="0.10em"),
            rx.text(c["empresa"], font_size="15px", color="#FFFFFF", font_weight="600"),
            rx.text(rx.cond(c["sube"], "▲", "▼"), font_size="13px", color=rx.cond(c["sube"], "#7BE3A6", "#FF8A8A")),
            rx.text(c["variacion"], font_size="16px", color=rx.cond(c["sube"], "#7BE3A6", "#FF8A8A"), font_weight="700"),
            spacing="2",
            align="center",
            padding_right="34px",
        )
    fila = rx.hstack(rx.foreach(State.cambios, item), spacing="0", align="center")
    return rx.box(
        rx.hstack(fila, fila, spacing="0", align="center", class_name="ticker-track"),
        background="linear-gradient(120deg, #071a3a 0%, #0b3fa8 55%, #0e7490 100%)",
        border_radius="12px",
        padding="12px 0",
        margin_bottom="16px",
        overflow="hidden",
        width="100%",
    )


def _slide_pulso() -> rx.Component:
    k = State.kpis_pulso
    return rx.vstack(
        ui.kpi_grid(
            [
                ui.kpi_card("FACTURACIÓN NETA", k["ingresos_fmt"], "36 unidades · jun–nov 2026", ui.BLUE, "wallet"),
                ui.kpi_card("EBITDA", k["ebitda_fmt"], "Margen 14,5% sobre ingresos", ui.GREEN, "trending-up"),
                ui.kpi_card("FLUJO DE CAJA LIBRE", k["fcf_fmt"], "25% del EBITDA generado", ui.AMBER, "activity"),
                ui.kpi_card("ROIC PONDERADO", k["roic_fmt"], "Costo de capital 15%", ui.SKY, "target"),
            ]
        ),
        rx.text(
            "Indicadores del período. Los filtros seleccionados se aplican a las cuatro láminas.",
            font_size="17px",
            color="var(--text)",
            line_height="1.6",
            margin="6px 0 18px 0",
        ),
        rx.tabs.root(
            rx.tabs.list(
                rx.tabs.trigger("Capital", value="cap", style={"font_size": "15px", "font_weight": "600", "padding": "9px 18px"}),
                rx.tabs.trigger("Caja y costo", value="caja", style={"font_size": "15px", "font_weight": "600", "padding": "9px 18px"}),
                rx.tabs.trigger("Personas y dato", value="datos", style={"font_size": "15px", "font_weight": "600", "padding": "9px 18px"}),
                style={"gap": "4px", "margin_bottom": "14px"},
            ),
            rx.tabs.content(
                ui.responsive_grid(
                    [
                        ui.chart_card(
                            "¿Quién factura y aun así no retorna?",
                            "Las 10 unidades de mayor facturación. Sobre la línea punteada, crean valor; debajo, consumen capital.",
                            State.fig_burbuja,
                            "520px",
                        ),
                        ui.chart_card(
                            "Trayectoria mensual del Holding",
                            "Ingresos netos y margen EBITDA mes a mes. La línea marca la tendencia del margen.",
                            State.fig_tendencia,
                            "520px",
                        ),
                    ],
                    min_width="720px",
                ),
                value="cap",
            ),
            rx.tabs.content(
                ui.responsive_grid(
                    [
                        ui.chart_card(
                            "¿A dónde se fue el dinero?",
                            "Cascada de caja del período: de la facturación al flujo libre, pasando por costo, OPEX y CAPEX.",
                            State.fig_cascada,
                            "520px",
                        ),
                        ui.chart_card(
                            "¿Dónde se consume el costo?",
                            "OPEX sobre ingresos por unidad. Las barras más largas son las que presionan el margen del Holding.",
                            State.fig_opex,
                            "520px",
                        ),
                    ],
                    min_width="720px",
                ),
                value="caja",
            ),
            rx.tabs.content(
                ui.responsive_grid(
                    [
                        ui.chart_card(
                            "¿Qué unidad rinde por persona?",
                            "Ingreso anualizado por colaborador: productividad relativa entre unidades de distinto tamaño.",
                            State.fig_productividad,
                            "520px",
                        ),
                        ui.chart_card(
                            "¿A tiempo y con cifras definitivas?",
                            "Porcentaje de entregas dentro de los 5 días hábiles (verde azulado) y de cifras ya definitivas (azul), por capa.",
                            State.fig_sla,
                            "520px",
                        ),
                    ],
                    min_width="720px",
                ),
                value="datos",
            ),
            default_value="cap",
            width="100%",
        ),
        spacing="0",
        width="100%",
        align="start",
    )


def _slide_capas() -> rx.Component:
    return rx.vstack(
        rx.text(
            "Cada capa tiene un mandato distinto y por eso se mide distinto: la Capa 1 sostiene la caja, "
            "la Capa 3 consume inversión y la Capa 5 exige decisión.",
            font_size="17px",
            color="var(--text)",
            line_height="1.6",
            margin="0 0 16px 0",
        ),
        rx.hstack(
            rx.foreach(State.resumen_capas, _layer_card),
            spacing="2",
            wrap="wrap",
            width="100%",
            align="stretch",
            margin_bottom="18px",
        ),
        tables.matriz_table(),
        spacing="0",
        width="100%",
        align="start",
    )


def _slide_excepciones() -> rx.Component:
    return rx.vstack(
        rx.text(
            "Solo lo que exige decisión: ROIC por debajo del costo de capital, caja negativa o cierre tardío. "
            "El resto del padrón no se muestra para no diluir la conversación.",
            font_size="17px",
            color="var(--text)",
            line_height="1.6",
            margin="0 0 16px 0",
        ),
        rx.foreach(State.filas_matriz, lambda r: rx.box()),
        tables.eficiencia_table(),
        spacing="0",
        width="100%",
        align="start",
    )


def _slide_cierre() -> rx.Component:
    k = State.kpis_censo
    return rx.vstack(
        ui.kpi_grid(
            [
                ui.kpi_card("UNIDADES EN CENSO", k["empresas_fmt"], "36 identificadas · 6 por conciliar", ui.BLUE, "building-2"),
                ui.kpi_card("SLA DE CIERRE", k["sla_fmt"], k["sla_detalle"], ui.GREEN, "clock"),
                ui.kpi_card("CIERRE DEFINITIVO", k["def_fmt"], k["def_detalle"], ui.BLUE, "shield-check"),
                ui.kpi_card("OBSERVACIONES", k["alertas_fmt"], k["alertas_detalle"], ui.RED, "triangle-alert"),
            ]
        ),
        rx.text(
            "El dato llega tarde y a medias: la mitad de las entregas incumple el quinto día hábil. "
            "Sin cierre homologado, la lámina 1 se lee con reservas.",
            font_size="17px",
            color="var(--text)",
            line_height="1.6",
            margin="6px 0 18px 0",
        ),
        tables.censo_table(),
        spacing="0",
        width="100%",
        align="start",
    )


def page() -> rx.Component:
    return ui.shell(
        rx.vstack(
            _hero(),
            _cinta(),
            ui.filter_bar(),
            rx.tabs.root(
                rx.tabs.list(
                    rx.tabs.trigger("1 · Pulso", value="pulso", style={"font_size": "16px", "font_weight": "600", "padding": "10px 20px", "border_radius": "9px", "color": "var(--muted)"}),
                    rx.tabs.trigger("2 · Capas", value="capas", style={"font_size": "16px", "font_weight": "600", "padding": "10px 20px", "border_radius": "9px", "color": "var(--muted)"}),
                    rx.tabs.trigger("3 · Excepciones", value="excepciones", style={"font_size": "16px", "font_weight": "600", "padding": "10px 20px", "border_radius": "9px", "color": "var(--muted)"}),
                    rx.tabs.trigger("4 · Cierre", value="cierre", style={"font_size": "16px", "font_weight": "600", "padding": "10px 20px", "border_radius": "9px", "color": "var(--muted)"}),
                    style={
                        "gap": "6px",
                        "padding": "6px",
                        "background": "var(--surface)",
                        "border": "1px solid var(--border)",
                        "border_radius": "14px",
                        "margin_bottom": "18px",
                        "width": "100%",
                    },
                ),
                rx.tabs.content(_slide_pulso(), value="pulso"),
                rx.tabs.content(_slide_capas(), value="capas"),
                rx.tabs.content(_slide_excepciones(), value="excepciones"),
                rx.tabs.content(_slide_cierre(), value="cierre"),
                default_value="pulso",
                width="100%",
            ),
            detalle.detalle_dialog(),
            spacing="0",
            width="100%",
            align="start",
        )
    )
