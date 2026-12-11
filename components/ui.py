"""Componentes visuales compartidos: shell, filtros, tarjetas y badges."""

from __future__ import annotations

from typing import Any

import reflex as rx

from palette import (
    AMBER,
    AMBER_SOFT,
    BG,
    BLUE,
    BORDER,
    CARD,
    DEEP,
    GRAY,
    GREEN,
    HOVER,
    MUTED,
    NAVY,
    P600,
    P700,
    PURPLE,
    RED,
    SKY,
    SKY_LINE,
    SKY_SOFT,
    SLATE,
    TEAL,
)
from state import OPCIONES_CAPA, OPCIONES_DIVISION, OPCIONES_ESTADO, OPCIONES_MES, OPCIONES_ORIGEN, State

FUENTE = "Inter, 'Segoe UI', system-ui, -apple-system, sans-serif"

NAVY_SIDE = "#071A3A"
SIDE_LINE = "rgba(255,255,255,0.07)"
SIDE_TEXT = "#B9C9DB"
SIDE_MUTED = "#6E8299"
SIDE_ACTIVE = "rgba(11, 95, 255, 0.22)"
MINT = "#00E0A1"


def _nav(icono: str, etiqueta: str, href: str, path: str, badge: str = "") -> rx.Component:
    activo = State.router.page.path == path
    return rx.link(
        rx.hstack(
            rx.box(
                rx.icon(icono, size=17, color=rx.cond(activo, "white", SIDE_TEXT)),
                width="30px",
                height="30px",
                border_radius="8px",
                display="flex",
                align_items="center",
                justify_content="center",
                bg=rx.cond(activo, "rgba(255,255,255,0.14)", "rgba(255,255,255,0.05)"),
                flex_shrink="0",
            ),
            rx.text(
                etiqueta,
                font_size="14.5px",
                font_weight=rx.cond(activo, "650", "500"),
                color=rx.cond(activo, "#FFFFFF", SIDE_TEXT),
                letter_spacing="0.01em",
            ),
            rx.spacer(),
            rx.cond(
                badge != "",
                rx.box(
                    rx.text(badge, font_size="11px", color=NAVY_SIDE, font_weight="700"),
                    bg=MINT,
                    border_radius="full",
                    padding="1px 8px",
                ),
                rx.box(),
            ),
            spacing="3",
            width="100%",
            padding="7px 10px",
            border_radius="10px",
            bg=rx.cond(activo, SIDE_ACTIVE, "transparent"),
            border_left=rx.cond(activo, f"3px solid {MINT}", "3px solid transparent"),
            box_shadow=rx.cond(activo, "inset 0 1px 0 rgba(255,255,255,0.08)", "none"),
            _hover={"bg": "rgba(255,255,255,0.06)"},
        ),
        href=href,
        width="100%",
        style={"text_decoration": "none"},
    )


def sidebar() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.box(
                rx.icon("hexagon", size=20, color="white"),
                width="38px",
                height="38px",
                border_radius="11px",
                bg="linear-gradient(135deg, #0B5FFF 0%, #00D1B2 100%)",
                display="flex",
                align_items="center",
                justify_content="center",
                flex_shrink="0",
                box_shadow="0 6px 16px rgba(11,95,255,0.35)",
            ),
            rx.vstack(
                rx.text("HOLDING", font_size="14px", font_weight="750", color="white", letter_spacing="0.10em"),
                rx.text("CONTROL TOWER", font_size="9px", font_weight="500", color=SIDE_MUTED, letter_spacing="0.16em"),
                spacing="0",
                align="start",
            ),
            spacing="3",
            align="center",
            width="100%",
            padding="2px 6px",
        ),
        rx.box(height="1px", bg=SIDE_LINE, width="100%", margin="16px 0 12px 0"),
        rx.text("ANÁLISIS", font_size="10px", color=SIDE_MUTED, letter_spacing="0.18em", font_weight="700", padding="0 12px 6px 12px"),
        _nav("activity", "Pulso del Holding", "/", "/"),
        _nav("layout-grid", "Matriz por Capas", "/matriz", "/matriz"),
        _nav("users", "Rentabilidad y Socios", "/eficiencia", "/eficiencia"),
        _nav("database", "Censo y Calidad", "/censo", "/censo", "36"),
        rx.box(height="1px", bg="rgba(255,255,255,0.07)", width="100%", margin="14px 0 10px 0"),
        rx.text("ROIC POR CAPA", font_size="10px", color=SIDE_MUTED, letter_spacing="0.16em", font_weight="700", padding="0 12px 6px 12px"),
        rx.vstack(
            rx.foreach(
                State.resumen_capas,
                lambda c: rx.hstack(
                    rx.box(width="8px", height="8px", border_radius="full", bg=c["capa_color"], flex_shrink="0"),
                    rx.text(c["nombre"], font_size="12.5px", color=SIDE_TEXT, width="58px"),
                    rx.spacer(),
                    rx.text(c["roic_fmt"], font_size="12.5px", color="#FFFFFF", font_weight="650"),
                    spacing="2",
                    align="center",
                    width="100%",
                    padding="5px 12px",
                ),
            ),
            spacing="0",
            width="100%",
        ),
        rx.spacer(),
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.box(width="7px", height="7px", border_radius="full", bg=MINT, box_shadow="0 0 8px #00E0A1"),
                    rx.text("CIERRE NOVIEMBRE", font_size="10px", color="#DCE7F2", font_weight="700", letter_spacing="0.08em"),
                    spacing="2",
                    align="center",
                ),
                rx.text("36 unidades identificadas", font_size="12px", color="#DCE7F2"),
                rx.text("6 registros por conciliar", font_size="11px", color=SIDE_MUTED),
                spacing="1",
                align="start",
                width="100%",
            ),
            bg="rgba(255,255,255,0.05)",
            border="1px solid rgba(255,255,255,0.08)",
            border_radius="12px",
            padding="12px",
            width="100%",
            margin_bottom="10px",
        ),
        rx.hstack(
            rx.box(
                "CH",
                width="34px",
                height="34px",
                border_radius="full",
                bg="rgba(255,255,255,0.10)",
                color="white",
                font_size="12px",
                font_weight="700",
                display="flex",
                align_items="center",
                justify_content="center",
                flex_shrink="0",
            ),
            rx.vstack(
                rx.text("Comité de Holding", font_size="12.5px", color="white", font_weight="600"),
                rx.text("Sesión ejecutiva", font_size="10.5px", color=SIDE_MUTED),
                spacing="0",
                align="start",
            ),
            spacing="3",
            align="center",
            width="100%",
            padding="6px",
        ),
        spacing="2",
        width="268px",
        min_width="268px",
        height="100vh",
        position="sticky",
        top="0",
        background="linear-gradient(180deg, #071a3a 0%, #0b3fa8 55%, #0e7490 100%)",
        border_right="1px solid rgba(255,255,255,0.06)",
        padding="22px 14px",
        align="start",
        overflow_y="auto",
    )


def _top_bar() -> rx.Component:
    return rx.hstack(
        rx.hstack(
            rx.box(width="6px", height="6px", border_radius="full", bg=P600),
            rx.text(
                "HOLDING · SIMULACIÓN ECONÓMICA",
                font_size="9px",
                color=MUTED,
                letter_spacing="0.14em",
                font_weight="700",
            ),
            spacing="2",
            align="center",
        ),
        rx.spacer(),
        rx.color_mode.button(size="2", variant="ghost", radius="full"),
        rx.box(
            rx.text("SIMULACIÓN", font_size="8.5px", color=P600, font_weight="800", letter_spacing="0.12em"),
            bg=HOVER,
            border=f"1px solid {SKY_LINE}",
            border_radius="full",
            padding="3px 10px",
        ),
        rx.hstack(
            rx.icon("calendar-clock", size=12, color=MUTED),
            rx.text("Corte 30 Nov 2026", font_size="10px", color=MUTED, font_weight="600"),
            spacing="2",
            align="center",
        ),
        width="100%",
        align="center",
        padding="9px 14px",
        bg=CARD,
        border=f"1px solid {BORDER}",
        border_radius="10px",
        margin_bottom="18px",
        box_shadow="0 10px 30px rgba(11, 31, 51, 0.08)",
    )


def shell(content: rx.Component) -> rx.Component:
    return rx.hstack(
        sidebar(),
        rx.box(
            _top_bar(),
            content,
            flex="1",
            min_width="0",
            height="100vh",
            overflow_y="auto",
            bg=BG,
            padding="18px 28px 36px 28px",
        ),
        spacing="0",
        align="start",
        width="100%",
        min_height="100vh",
        font_family=FUENTE,
        bg=BG,
        class_name=State.paleta,
    )


def page_header(titulo: Any, subtitulo: str, extra: rx.Component | None = None) -> rx.Component:
    return rx.hstack(
        rx.vstack(
            rx.heading(titulo, font_size="26px", font_weight="750", color=NAVY, letter_spacing="-0.02em", line_height="1.2"),
            rx.text(subtitulo, font_size="13px", color=MUTED, line_height="1.5", max_width="900px"),
            spacing="1",
            align="start",
        ),
        rx.spacer(),
        extra if extra is not None else rx.box(),
        width="100%",
        align="start",
        margin_bottom="16px",
    )


def _campo(etiqueta: str, control: rx.Component, ancho: str = "160px") -> rx.Component:
    return rx.vstack(
        rx.text(etiqueta, font_size="9px", color=MUTED, font_weight="700", letter_spacing="0.06em"),
        rx.box(control, width=ancho),
        spacing="1",
        align="start",
    )


def _select(items: list[str], value: Any, on_change: Any, ancho: str = "100%", key: Any = None) -> rx.Component:
    return rx.select(
        items,
        value=value,
        on_change=on_change,
        size="2",
        variant="surface",
        radius="medium",
        width=ancho,
        color_scheme="gray",
        key=key,
    )


def filter_bar(mostrar_estado: bool = False) -> rx.Component:
    controles = [
        _campo("MES", _select(OPCIONES_MES, State.mes, State.set_mes), "150px"),
        _campo("CAPA", _select(OPCIONES_CAPA, State.capa, State.set_capa), "130px"),
        _campo("TIPO DE NEGOCIO", _select(OPCIONES_DIVISION, State.division, State.set_division), "190px"),
        _campo("ORIGEN DE DATO", _select(OPCIONES_ORIGEN, State.origen, State.set_origen), "180px"),
    ]
    if mostrar_estado:
        controles.append(
            _campo(
                "ESTADO",
                _select(OPCIONES_ESTADO, State.estado_censo, State.set_estado_censo),
                "160px",
            )
        )
    controles.append(
        rx.hstack(
            rx.switch(
                checked=State.solo_socios,
                on_change=State.set_solo_socios,
                color_scheme="blue",
                size="2",
            ),
            rx.vstack(
                rx.text("Solo socios terceros", font_size="10.5px", color=SLATE, font_weight="600"),
                rx.text("Filtra empresas con participación < 100%", font_size="8.5px", color=MUTED),
                spacing="0",
                align="start",
            ),
            spacing="3",
            align="center",
            padding_top="12px",
        )
    )
    controles.append(
        rx.button(
            rx.icon("rotate-ccw", size=13),
            "Limpiar",
            on_click=State.limpiar_filtros,
            variant="soft",
            color_scheme="gray",
            size="2",
            margin_top="12px",
        )
    )
    return rx.box(
        rx.hstack(*controles, spacing="4", align="end", wrap="wrap", width="100%"),
        bg=CARD,
        border=f"1px solid {BORDER}",
        border_radius="12px",
        padding="14px 16px",
        width="100%",
        margin_bottom="16px",
        box_shadow="0 10px 30px rgba(11, 31, 51, 0.08)",
    )


def kpi_card(titulo: str, valor: Any, detalle: Any, color: str, icono: str) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text(titulo, font_size="10px", color=MUTED, font_weight="600", letter_spacing="0.04em"),
                rx.spacer(),
                rx.box(
                    rx.icon(icono, size=14, color=color),
                    padding="5px",
                    border_radius="7px",
                    bg=HOVER,
                ),
                width="100%",
                align="center",
            ),
            rx.text(valor, font_size="40px", font_weight="700", color=color, letter_spacing="-0.02em", line_height="1.15"),
            rx.text(detalle, font_size="10px", color=MUTED, line_height="1.45"),
            spacing="1",
            align="start",
            width="100%",
            height="100%",
        ),
        class_name="kpi-anim",
        bg=CARD,
        border=f"1px solid {BORDER}",
        border_top=f"3px solid {color}",
        border_radius="10px",
        padding="15px 16px",
        min_height="122px",
        flex="1 1 185px",
        box_shadow="0 10px 30px rgba(11, 31, 51, 0.08)",
        _hover={"box_shadow": "0 6px 18px rgba(15, 23, 42, 0.07)"},
        transition="box-shadow 160ms ease",
    )


def kpi_grid(cards: list[rx.Component]) -> rx.Component:
    return rx.hstack(*cards, spacing="3", wrap="wrap", width="100%", align="stretch", margin_bottom="16px")


def insight_card(etiqueta: Any, texto: Any, color: str) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.box(width="6px", height="6px", border_radius="full", bg=color),
                rx.text(etiqueta, font_size="9px", color=color, font_weight="800", letter_spacing="0.08em"),
                spacing="2",
                align="center",
            ),
            rx.text(texto, font_size="10.5px", color=SLATE, line_height="1.6"),
            spacing="2",
            align="start",
        ),
        bg=CARD,
        border=f"1px solid {BORDER}",
        border_left=f"4px solid {color}",
        border_radius="8px",
        padding="12px 14px",
        flex="1 1 280px",
        height="100%",
    )


def section_header(titulo: str, subtitulo: str = "") -> rx.Component:
    return rx.hstack(
        rx.vstack(
            rx.text(titulo, font_size="14px", color=NAVY, font_weight="650", letter_spacing="0"),
            rx.text(subtitulo, font_size="10px", color=MUTED, line_height="1.4") if subtitulo else rx.box(),
            spacing="0",
            align="start",
        ),
        rx.spacer(),
        width="100%",
        margin_bottom="10px",
    )


def chart_card(titulo: str, subtitulo: str, figura: Any, alto: str = "440px") -> rx.Component:
    return rx.box(
        rx.vstack(
            section_header(titulo, subtitulo),
            rx.plotly(
                data=figura,
                config={"displayModeBar": False, "responsive": True, "displaylogo": False},
                use_resize_handler=True,
                style={"width": "100%"},
            ),
            rx.el.details(
                rx.el.summary(
                    "Explicación del gráfico",
                    style={"font_size": "13px", "color": MUTED, "cursor": "pointer", "padding": "8px 0 4px 0"},
                ),
                rx.text(
                    "Cómo se lee: ",
                    subtitulo,
                    " Cada punto o barra representa una unidad del Holding; el tamaño, el color y la "
                    "posición tienen un significado fijo. Use los filtros de arriba para acotar la lectura.",
                    font_size="13px",
                    color=MUTED,
                    line_height="1.65",
                ),
            ),
            spacing="0",
            align="start",
            width="100%",
        ),
        bg=CARD,
        border=f"1px solid {BORDER}",
        border_radius="12px",
        padding="16px",
        width="100%",
        min_height=alto,
        box_shadow="0 10px 30px rgba(11, 31, 51, 0.08)",
    )


def responsive_grid(items: list[rx.Component], min_width: str = "300px", gap: str = "16px") -> rx.Component:
    return rx.box(
        *items,
        style={
            "display": "grid",
            "gridTemplateColumns": f"repeat(auto-fit, minmax({min_width}, 1fr))",
            "gap": gap,
            "width": "100%",
        },
    )


def badge(texto: Any, color: Any = "gray", variant: str = "soft") -> rx.Component:
    return rx.badge(texto, color_scheme=color, variant=variant, size="1", radius="full")


def dot(color: str, size: str = "7px") -> rx.Component:
    return rx.box(width=size, height=size, border_radius="full", bg=color, flex_shrink="0")


def version_badge(version: Any) -> rx.Component:
    return rx.badge(
        version,
        color_scheme=rx.match(
            version,
            ("Definitivo", "green"),
            ("Ajustado", "amber"),
            "gray",
        ),
        variant="soft",
        size="1",
        radius="full",
    )


def empty_state(mensaje: str = "Sin información para los filtros seleccionados") -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.icon("database", size=22, color=MUTED),
            rx.text(mensaje, font_size="11px", color=MUTED),
            spacing="2",
            align="center",
        ),
        padding="28px",
        width="100%",
        display="flex",
        justify_content="center",
    )


def ocultar_sin_datos(contenido: rx.Component) -> rx.Component:
    """Muestra el bloque solo si la selección de filtros tiene empresas."""
    return rx.cond(State.hay_datos, contenido, rx.box())


def sin_datos_panel() -> rx.Component:
    """Panel único de estado vacío: explica el motivo y ofrece salida en un clic."""
    return rx.box(
        rx.vstack(
            rx.box(
                rx.icon("search-x", size=24, color=P600),
                width="54px",
                height="54px",
                border_radius="full",
                bg=HOVER,
                display="flex",
                align_items="center",
                justify_content="center",
            ),
            rx.text(
                "Esta combinación no tiene empresas",
                font_size="16px",
                font_weight="750",
                color=NAVY,
                letter_spacing="-0.01em",
            ),
            rx.text(
                "Vista: ",
                State.scope_titulo,
                ". La capa y la división se cruzan: por ejemplo, Agroindustria solo tiene Fibex Agro en "
                "Capa 3 y Agropecuaria El Paraíso en Capa 4. Ajusta un filtro para ver los indicadores.",
                font_size="10.5px",
                color=MUTED,
                line_height="1.6",
                max_width="560px",
                text_align="center",
            ),
            rx.hstack(
                rx.button(
                    rx.icon("rotate-ccw", size=14),
                    "Limpiar filtros",
                    on_click=State.limpiar_filtros,
                    size="2",
                    radius="medium",
                    bg=DEEP,
                    color="white",
                    _hover={"bg": P700},
                ),
                rx.text("Mes · Capa · División · Origen · Socios", font_size="9px", color=MUTED),
                spacing="3",
                align="center",
                wrap="wrap",
                justify="center",
            ),
            spacing="3",
            align="center",
            width="100%",
        ),
        bg=CARD,
        border=f"1px solid {BORDER}",
        border_radius="12px",
        padding="40px 24px",
        width="100%",
        margin_top="4px",
    )


def sin_datos_banner() -> rx.Component:
    """Aviso accionable cuando la combinación de filtros no tiene empresas."""
    return rx.box(
        rx.hstack(
            rx.icon("filter", size=18, color=AMBER),
            rx.vstack(
                rx.text(
                    "No hay empresas para la combinación de filtros actual",
                    font_size="11px",
                    font_weight="700",
                    color=NAVY,
                ),
                rx.text(
                    "Vista: ",
                    State.scope_titulo,
                    ". Prueba quitando la Capa o la División; por ejemplo, Agroindustria tiene empresas en Capa 3 y Capa 4.",
                    font_size="9px",
                    color=SLATE,
                ),
                spacing="0",
                align="start",
            ),
            rx.spacer(),
            rx.button(
                "Quitar filtros",
                on_click=State.limpiar_filtros,
                size="2",
                variant="soft",
                color_scheme="gray",
            ),
            spacing="3",
            align="center",
            width="100%",
        ),
        bg=AMBER_SOFT,
        border="1px solid #f3d9a4",
        border_radius="10px",
        padding="12px 14px",
        width="100%",
        margin_bottom="16px",
    )
