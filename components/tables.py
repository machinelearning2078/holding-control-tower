"""Tablas corporativas reutilizables."""

from __future__ import annotations

from typing import Any

import reflex as rx

from components.ui import AMBER, BLUE, BORDER, GREEN, MUTED, NAVY, RED, SLATE, badge, dot
from state import State

TD_STYLE = {
    "padding": "9px 8px",
    "border_bottom": f"1px solid {BORDER}",
    "vertical_align": "middle",
}
TH_STYLE = {
    "padding": "8px 8px",
    "background": "#EEF4FB",
    "border_bottom": f"1px solid {BORDER}",
    "white_space": "nowrap",
}
PURPLE_TEXT = "#6366F1"


def _th(label: str, alinear: str = "left") -> rx.Component:
    return rx.table.column_header_cell(
        rx.text(
            label,
            font_size="13.5px",
            color=MUTED,
            font_weight="750",
            letter_spacing="0.07em",
            text_align=alinear,
            white_space="nowrap",
        ),
        style=TH_STYLE,
    )


def _td(contenido: Any, alinear: str = "left", ahora: bool = True) -> rx.Component:
    return rx.table.cell(
        contenido,
        style={**TD_STYLE, "text_align": alinear, "white_space": "nowrap" if ahora else "normal"},
    )


def _tabla(headers: list[tuple[str, str]], body: rx.Component, min_width: str = "1150px") -> rx.Component:
    return rx.box(
        rx.table.root(
            rx.table.header(rx.table.row(*[_th(h, a) for h, a in headers])),
            rx.table.body(body),
            variant="ghost",
            size="1",
            width="100%",
            style={"minWidth": min_width, "borderCollapse": "collapse"},
        ),
        width="100%",
        overflow_x="auto",
        border=f"1px solid {BORDER}",
        border_radius="10px",
        bg="var(--surface)",
    )


def _empresa_cell(nombre: Any, sector: Any, color: Any) -> rx.Component:
    return rx.hstack(
        rx.box(width="3px", height="26px", border_radius="full", bg=color, flex_shrink="0"),
        rx.vstack(
            rx.text(nombre, font_size="13.5px", font_weight="650", color=NAVY, white_space="nowrap"),
            rx.text(sector, font_size="13.5px", color=MUTED, white_space="nowrap"),
            spacing="0",
            align="start",
        ),
        spacing="2",
        align="center",
    )


def _valor_semaforo(valor: Any, color: Any, tamano: str = "10.5px") -> rx.Component:
    return rx.hstack(
        dot(color, "6px"),
        rx.text(valor, font_size=tamano, font_weight="650", color=color),
        spacing="1",
        align="center",
    )


def matriz_table() -> rx.Component:
    def fila(r: Any) -> rx.Component:
        return rx.table.row(
            _td(_empresa_cell(r["empresa"], r["sector"], r["capa_color"])),
            _td(
                rx.hstack(
                    dot(r["capa_color"], "6px"),
                    rx.text(r["capa_corta"], font_size="14px", color=SLATE, font_weight="600"),
                    spacing="1",
                    align="center",
                )
            ),
            _td(rx.text(r["ingresos_fmt"], font_size="13.5px", color=NAVY, font_weight="650"), "right"),
            _td(rx.text(r["ebitda_fmt"], font_size="13.5px", color=SLATE), "right"),
            _td(_valor_semaforo(r["margen_fmt"], r["margen_color"]), "right"),
            _td(_valor_semaforo(r["fcf_fmt"], r["fcf_color"]), "right"),
            _td(_valor_semaforo(r["roic_fmt"], r["roic_color"]), "right"),
            _td(_valor_semaforo(r["opex_fmt"], r["opex_color"]), "right"),
            _td(
                rx.badge(r["sla_fmt"], color_scheme=r["sla_esquema"], variant="soft", size="1", radius="full"),
                "center",
            ),
            _td(
                rx.badge(r["version"], color_scheme=r["version_color"], variant="soft", size="1", radius="full"),
                "center",
            ),
            _td(
                rx.badge(
                    r["alertas"],
                    color_scheme=rx.cond(r["tiene_alertas"], "red", "gray"),
                    variant="soft",
                    size="1",
                    radius="full",
                ),
                "center",
            ),
            _td(
                rx.button(
                    "Ver",
                    on_click=State.ver_empresa(r["empresa_id"]),
                    size="1",
                    variant="ghost",
                    color=BLUE, font_weight="600",
                ),
                "center",
            ),
        )

    return _tabla(
        [
            ("EMPRESA", "left"),
            ("CAPA", "left"),
            ("INGRESOS", "right"),
            ("EBITDA", "right"),
            ("MARGEN", "right"),
            ("FCF", "right"),
            ("ROIC", "right"),
            ("OPEX/ING.", "right"),
            ("SLA", "center"),
            ("VERSIÓN", "center"),
            ("ALERTAS", "center"),
            ("", "center"),
        ],
        rx.foreach(State.filas_matriz, fila),
        min_width="1220px",
    )


def censo_table() -> rx.Component:
    def fila(r: Any) -> rx.Component:
        return rx.table.row(
            _td(_empresa_cell(r["empresa"], r["sector"], r["capa_color"])),
            _td(rx.text(r["capa_corta"], font_size="14px", color=SLATE, font_weight="600")),
            _td(
                rx.hstack(
                    dot(r["estado_color"], "6px"),
                    rx.text(r["estado"], font_size="14px", color=SLATE),
                    spacing="1",
                    align="center",
                )
            ),
            _td(rx.text(r["origen"], font_size="14px", color=SLATE)),
            _td(
                rx.badge(r["version"], color_scheme=r["version_color"], variant="soft", size="1", radius="full"),
                "center",
            ),
            _td(
                rx.badge(r["dia_fmt"], color_scheme=r["sla_esquema"], variant="soft", size="1", radius="full"),
                "center",
            ),
            _td(
                rx.text(r["sla_fmt"], font_size="14.5px", color=r["sla_color"], font_weight="650"),
                "right",
            ),
            _td(
                rx.badge(
                    r["alertas"],
                    color_scheme=rx.cond(r["tiene_alertas"], "red", "gray"),
                    variant="soft",
                    size="1",
                    radius="full",
                ),
                "center",
            ),
            _td(
                rx.text(
                    r["nota"],
                    font_size="8.5px",
                    color=MUTED,
                    max_width="250px",
                    overflow="hidden",
                    text_overflow="ellipsis",
                ),
                ahora=False,
            ),
            _td(
                rx.button(
                    "Ver",
                    on_click=State.ver_empresa(r["empresa_id"]),
                    size="1",
                    variant="ghost",
                    color=BLUE, font_weight="600",
                ),
                "center",
            ),
        )

    return _tabla(
        [
            ("EMPRESA", "left"),
            ("CAPA", "left"),
            ("ESTADO", "left"),
            ("FUENTE", "left"),
            ("VERSIÓN", "center"),
            ("DÍA HÁBIL", "center"),
            ("SLA", "right"),
            ("ALERTAS", "center"),
            ("OBSERVACIÓN DE CENSO", "left"),
            ("", "center"),
        ],
        rx.foreach(State.filas_censo, fila),
        min_width="1240px",
    )


def eficiencia_table() -> rx.Component:
    def fila(r: Any) -> rx.Component:
        return rx.table.row(
            _td(_empresa_cell(r["empresa"], r["sector"], r["capa_color"])),
            _td(rx.text(r["capa_corta"], font_size="14px", color=SLATE, font_weight="600")),
            _td(
                rx.badge(
                    r["socios_label"],
                    color_scheme=r["socios_color"],
                    variant="soft",
                    size="1",
                    radius="full",
                ),
                "center",
            ),
            _td(rx.text(r["ingresos_fmt"], font_size="13.5px", color=NAVY, font_weight="650"), "right"),
            _td(_valor_semaforo(r["opex_fmt"], r["opex_color"]), "right"),
            _td(rx.text(r["productividad_fmt"], font_size="13.5px", color=SLATE), "right"),
            _td(rx.text(r["margen_fmt"], font_size="13.5px", color=r["margen_color"], font_weight="650"), "right"),
            _td(rx.text(r["ebitda_atribuible_fmt"], font_size="13.5px", color=SLATE), "right"),
            _td(rx.text(r["carga_corp_fmt"], font_size="13.5px", color=PURPLE_TEXT), "right"),
            _td(rx.text(r["headcount_fmt"], font_size="13.5px", color=MUTED), "right"),
            _td(
                rx.button(
                    "Ver",
                    on_click=State.ver_empresa(r["empresa_id"]),
                    size="1",
                    variant="ghost",
                    color=BLUE, font_weight="600",
                ),
                "center",
            ),
        )

    return _tabla(
        [
            ("EMPRESA", "left"),
            ("CAPA", "left"),
            ("SOCIOS", "center"),
            ("INGRESOS", "right"),
            ("OPEX/ING.", "right"),
            ("INGRESO/EMPLEADO", "right"),
            ("MARGEN", "right"),
            ("EBITDA ATRIBUIBLE", "right"),
            ("CARGA CORP.", "right"),
            ("HEADCOUNT", "right"),
            ("", "center"),
        ],
        rx.foreach(State.filas_eficiencia, fila),
        min_width="1180px",
    )


def top_table() -> rx.Component:
    def fila(r: Any) -> rx.Component:
        return rx.table.row(
            _td(_empresa_cell(r["empresa"], r["sector"], r["capa_color"])),
            _td(rx.text(r["capa_corta"], font_size="8.5px", color=SLATE)),
            _td(rx.text(r["ingresos_fmt"], font_size="13.5px", color=SLATE), "right"),
            _td(rx.text(r["ebitda_fmt"], font_size="13.5px", color=NAVY, font_weight="650"), "right"),
            _td(rx.text(r["margen_fmt"], font_size="13.5px", color=r["margen_color"], font_weight="650"), "right"),
            _td(rx.text(r["roic_fmt"], font_size="13.5px", color=r["roic_color"], font_weight="650"), "right"),
            _td(rx.text(r["fcf_fmt"], font_size="13.5px", color=r["fcf_color"]), "right"),
            _td(
                rx.button(
                    "Ver",
                    on_click=State.ver_empresa(r["empresa_id"]),
                    size="1",
                    variant="ghost",
                    color=BLUE, font_weight="600",
                ),
                "center",
            ),
        )

    return _tabla(
        [
            ("EMPRESA", "left"),
            ("CAPA", "left"),
            ("INGRESOS", "right"),
            ("EBITDA", "right"),
            ("MARGEN", "right"),
            ("ROIC", "right"),
            ("FCF", "right"),
            ("", "center"),
        ],
        rx.foreach(State.filas_top, fila),
        min_width="780px",
    )


def alertas_table() -> rx.Component:
    def fila(a: Any) -> rx.Component:
        return rx.table.row(
            _td(
                rx.badge(a["severidad"], color_scheme=a["severidad_color"], variant="soft", size="1", radius="full"),
                "center",
            ),
            _td(
                rx.vstack(
                    rx.text(a["empresa"], font_size="14.5px", font_weight="650", color=NAVY, white_space="nowrap"),
                    rx.text(f"{a['mes_label']} · {a['capa_corta']}", font_size="13.5px", color=MUTED),
                    spacing="0",
                    align="start",
                )
            ),
            _td(rx.text(a["tipo"], font_size="8.5px", color=SLATE, font_weight="600")),
            _td(
                rx.text(a["detalle"], font_size="8.5px", color=SLATE, line_height="1.4", max_width="360px", white_space="normal"),
                ahora=False,
            ),
            _td(
                rx.text(a["accion"], font_size="13.5px", color=MUTED, line_height="1.4", max_width="250px", white_space="normal"),
                ahora=False,
            ),
            _td(rx.text(a["impacto_fmt"], font_size="14px", color=RED, font_weight="650"), "right"),
        )

    return _tabla(
        [
            ("SEV.", "center"),
            ("EMPRESA / MES", "left"),
            ("TIPO", "left"),
            ("DETALLE", "left"),
            ("ACCIÓN SUGERIDA", "left"),
            ("IMPACTO", "right"),
        ],
        rx.foreach(State.filas_alertas, fila),
        min_width="1050px",
    )


def detalle_table(filas: Any) -> rx.Component:
    def fila(r: Any) -> rx.Component:
        return rx.table.row(
            _td(rx.text(r["mes"], font_size="14px", color=NAVY, font_weight="650")),
            _td(rx.text(r["base"], font_size="14px", color=SLATE), "right"),
            _td(rx.text(r["altas"], font_size="14px", color=GREEN), "right"),
            _td(rx.text(r["bajas"], font_size="14px", color=RED), "right"),
            _td(rx.text(r["ingresos"], font_size="14px", color=SLATE), "right"),
            _td(rx.text(r["ebitda"], font_size="14px", color=SLATE), "right"),
            _td(rx.text(r["fcf"], font_size="14px", color=SLATE), "right"),
            _td(
                rx.badge(
                    r["desviacion"],
                    color_scheme=r["desviacion_color"],
                    variant="soft",
                    size="1",
                    radius="full",
                ),
                "center",
            ),
            _td(
                rx.badge(r["version"], color_scheme=r["version_color"], variant="soft", size="1", radius="full"),
                "center",
            ),
            _td(
                rx.badge(r["dia"], color_scheme=r["sla_color"], variant="soft", size="1", radius="full"),
                "center",
            ),
        )

    return _tabla(
        [
            ("MES", "left"),
            ("BASE", "right"),
            ("ALTAS", "right"),
            ("BAJAS", "right"),
            ("INGRESOS", "right"),
            ("EBITDA", "right"),
            ("FCF", "right"),
            ("DESV. FÍS.", "center"),
            ("VERSIÓN", "center"),
            ("SLA", "center"),
        ],
        rx.foreach(filas, fila),
        min_width="860px",
    )



def pyl_table(filas):
    """Estado de resultados del periodo, en formato de lectura vertical."""
    def fila(r):
        return rx.table.row(
            _td(rx.text(r["concepto"], font_size="14px", color=NAVY, font_weight=r["fuerte"]), ahora=False),
            _td(rx.text(r["valor"], font_size="14.5px", color=r["color"], font_weight=r["fuerte"]), "right"),
            _td(rx.text(r["margen"], font_size="13.5px", color=MUTED), "right"),
        )
    return _tabla([("CONCEPTO", "left"), ("PERIODO", "right"), ("% S/ INGRESOS", "right")], rx.foreach(filas, fila), "560px")


def fuente_table(filas):
    """Registro simulado: origen, version y dia habil de cada mes."""
    def fila(r):
        return rx.table.row(
            _td(rx.text(r["mes"], font_size="14px", color=NAVY, font_weight="600")),
            _td(rx.text(r["origen"], font_size="13.5px", color=SLATE)),
            _td(rx.badge(r["version"], color_scheme=r["version_color"], variant="soft", size="1", radius="full")),
            _td(rx.text(r["dia"], font_size="13.5px", color=SLATE), "center"),
            _td(rx.text(r["base"], font_size="13.5px", color=SLATE), "right"),
            _td(rx.text(r["ticket"], font_size="13.5px", color=SLATE), "right"),
            _td(rx.text(r["ingresos"], font_size="13.5px", color=NAVY, font_weight="600"), "right"),
        )
    return _tabla(
        [("MES", "left"), ("ORIGEN", "left"), ("VERSION", "left"), ("DIA HABIL", "center"), ("BASE FISICA", "right"), ("TICKET", "right"), ("INGRESOS", "right")],
        rx.foreach(filas, fila),
        "820px",
    )
