"""Formato numérico corporativo en convención venezolana (1.234,56)."""

from __future__ import annotations

from palette import AMBER, GREEN, MUTED, P600, PURPLE, RED, SLATE, TEAL


def _n(valor: float, decimales: int = 0) -> str:
    """Miles con punto y decimales con coma."""
    texto = f"{abs(valor):,.{decimales}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def usd(valor: float, decimales: int = 0) -> str:
    """USD con separadores; conserva el signo delante del símbolo."""
    signo = "-" if valor < 0 else ""
    return f"{signo}${_n(valor, decimales)}"


def usd_m(valor: float, decimales: int = 0) -> str:
    """USD entero con separadores de miles: $93.466.044."""
    signo = "-" if valor < 0 else ""
    return f"{signo}${_n(valor, decimales)}"


def usd_k(valor: float) -> str:
    """USD en miles, para productividad."""
    signo = "-" if valor < 0 else ""
    if abs(valor) >= 1_000_000:
        return f"{signo}${_n(valor / 1_000_000, 1)} M"
    return f"{signo}${_n(valor / 1_000, 0)} K"


def pct(valor: float, decimales: int = 1) -> str:
    return f"{_n(valor, decimales)}%"


def num(valor: float, decimales: int = 0) -> str:
    return _n(valor, decimales)


def corto(texto: str, limite: int = 24) -> str:
    return texto if len(texto) <= limite else texto[: limite - 1] + "…"


def color_semaforo(semaforo: str) -> str:
    return {"verde": GREEN, "ambar": AMBER, "rojo": RED}.get(semaforo, MUTED)


def esquema_semaforo(semaforo: str) -> str:
    return {"verde": "green", "ambar": "amber", "rojo": "red"}.get(semaforo, "gray")


def color_version(version: str) -> str:
    return {"Definitivo": GREEN, "Ajustado": AMBER, "Preliminar": MUTED}.get(version, MUTED)


def esquema_version(version: str) -> str:
    return {"Definitivo": "green", "Ajustado": "amber", "Preliminar": "gray"}.get(version, "gray")


def color_estado(estado: str) -> str:
    return {
        "Operativa": GREEN,
        "En expansión": P600,
        "Iniciativa": TEAL,
        "Patrimonial": PURPLE,
        "En liquidación": AMBER,
        "Inactiva": MUTED,
        "En evaluación": MUTED,
        "No lucrativa": SLATE,
    }.get(estado, MUTED)


def esquema_estado(estado: str) -> str:
    return {
        "Operativa": "green",
        "En expansión": "blue",
        "Iniciativa": "teal",
        "Patrimonial": "purple",
        "En liquidación": "amber",
        "Inactiva": "gray",
        "En evaluación": "gray",
        "No lucrativa": "gray",
    }.get(estado, "gray")
