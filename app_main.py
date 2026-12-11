"""Punto de entrada de Holding Control Tower — Simulación Ecosistema 360."""

from __future__ import annotations

import reflex as rx

from pages import censo, eficiencia, matriz, pulso

app = rx.App(stylesheets=["/styles.css"])

app.add_page(
    pulso.page,
    route="/",
    title="Pulso del Ecosistema · Holding Control Tower",
    description="KPIs consolidados, ROIC y lectura de ecosistema de las 36 unidades identificadas del Holding.",
)
app.add_page(
    matriz.page,
    route="/matriz",
    title="Matriz por Capas · Holding Control Tower",
    description="Matriz de desempeño por capa estratégica con semáforos y ficha 360 por empresa.",
)
app.add_page(
    eficiencia.page,
    route="/eficiencia",
    title="Eficiencia y Socios · Holding Control Tower",
    description="OPEX/Ingresos, ingreso por empleado, sinergias y equidad con socios terceros.",
)
app.add_page(
    censo.page,
    route="/censo",
    title="Censo y Calidad · Holding Control Tower",
    description="Censo de 36 unidades identificadas, SLA de cierre en 5 días hábiles y excepciones de datos.",
)
