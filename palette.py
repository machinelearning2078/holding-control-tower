"""Paleta corporativa: azul profundo, papel claro y modo oscuro por variables CSS.

Los colores de estructura (fondo, superficie, texto, borde) son variables CSS para
que el conmutador claro/oscuro funcione sin recalcular la interfaz. Los colores de
datos (series, semáforos) son literales porque Plotly no interpreta variables CSS.
"""

from __future__ import annotations

# --- Estructura (sigue el tema claro/oscuro) --------------------------------
BG = "var(--bg)"
CARD = "var(--surface)"
CARD_2 = "var(--surface-2)"
BORDER = "var(--border)"
NAVY = "var(--text)"
TEXT = "var(--text)"
SLATE = "var(--text)"
MUTED = "var(--muted)"
GRAY = "var(--muted)"
HOVER = "var(--accent-soft)"
TINT = "var(--surface-2)"
SHADOW = "var(--shadow)"

# --- Azul corporativo (literal, también para gráficos) ----------------------
DEEP = "#0F2E4D"
P900 = "#0B2138"
P800 = "#0F2E4D"
P700 = "#0B3FA8"
P600 = "var(--accent)"
P500 = "#0091FF"
P400 = "#38BDF8"

SKY = "#2A6A93"
INDIGO = "#44546A"
SKY_SOFT = "rgba(42, 106, 147, 0.12)"
SKY_LINE = "rgba(42, 106, 147, 0.30)"

# --- Capas: rampa azul de profundo a gris -----------------------------------
CAPA_1 = "#1D4ED8"
CAPA_2 = "#DC2626"
CAPA_3 = "#16A34A"
CAPA_4 = "#F59E0B"
CAPA_5 = "#EA580C"

# --- Semántica ---------------------------------------------------------------
GREEN = "var(--ok)"
GREEN_SOFT = "rgba(27, 127, 77, 0.12)"
AMBER = "var(--warn)"
AMBER_SOFT = "rgba(161, 98, 7, 0.12)"
RED = "var(--bad)"
RED_SOFT = "rgba(192, 57, 43, 0.12)"
TEAL = "#0F766E"
PURPLE = "#44546A"

# --- Gráficos (siempre legibles en claro y oscuro) ---------------------------
CHART_TEXT = "#64748B"
CHART_GRID = "rgba(124, 141, 160, 0.22)"
CHART_HOVER = "#0B1F33"

# Compatibilidad con módulos que ya usaban estos nombres.
BLUE = P600
CHART_BLUE = "#2E6BE6"
CHART_GREEN = "#00A86B"
CHART_AMBER = "#C2410C"
CHART_RED = "#E11D48"
