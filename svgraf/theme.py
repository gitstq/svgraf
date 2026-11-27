"""Built-in editorial design themes.

Themes are immutable value objects. Each chart renderer receives a Theme and
uses only its palette and typography fields, which keeps visual decisions in
one place and makes output deterministic.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

__all__ = ["Theme", "THEMES", "get_theme", "theme_names"]


@dataclass(frozen=True)
class Theme:
    """A complete visual palette for one chart."""

    name: str
    bg: str
    surface: str
    fg: str
    muted: str
    border: str
    accent: str
    accent2: str
    positive: str
    negative: str
    font: str
    size: int
    radius: int = 4
    stroke: float = 1.0


THEMES: Dict[str, Theme] = {
    "light": Theme(
        name="light",
        bg="#ffffff",
        surface="#f7f8fa",
        fg="#1b1f24",
        muted="#6b7280",
        border="#d8dde4",
        accent="#2563eb",
        accent2="#0891b2",
        positive="#15803d",
        negative="#b91c1c",
        font="system-ui, -apple-system, 'Segoe UI', sans-serif",
        size=14,
    ),
    "dark": Theme(
        name="dark",
        bg="#0f1115",
        surface="#191c23",
        fg="#e8eaed",
        muted="#9aa1ad",
        border="#343a46",
        accent="#7aa2f7",
        accent2="#4dd0e1",
        positive="#6ee7a8",
        negative="#fca5a5",
        font="system-ui, -apple-system, 'Segoe UI', sans-serif",
        size=14,
    ),
    "blueprint": Theme(
        name="blueprint",
        bg="#0d2b45",
        surface="#123954",
        fg="#eaf4ff",
        muted="#9fc4e3",
        border="#4d82ad",
        accent="#7dd3fc",
        accent2="#fbbf24",
        positive="#86efac",
        negative="#fda4af",
        font="'Courier New', ui-monospace, monospace",
        size=13,
    ),
    "mono": Theme(
        name="mono",
        bg="#ffffff",
        surface="#f2f2f2",
        fg="#111111",
        muted="#666666",
        border="#999999",
        accent="#111111",
        accent2="#555555",
        positive="#222222",
        negative="#777777",
        font="ui-monospace, 'SFMono-Regular', Consolas, monospace",
        size=13,
        radius=0,
    ),
    "pastel": Theme(
        name="pastel",
        bg="#fffdf9",
        surface="#fdf3e7",
        fg="#3d3733",
        muted="#8c7f76",
        border="#e8d9c8",
        accent="#e08d79",
        accent2="#7fb2a6",
        positive="#83b583",
        negative="#d98b8b",
        font="system-ui, -apple-system, 'Segoe UI', sans-serif",
        size=14,
        radius=8,
    ),
    "neon": Theme(
        name="neon",
        bg="#0a0a12",
        surface="#151528",
        fg="#f2f2ff",
        muted="#a09fc4",
        border="#3a3a63",
        accent="#00e5ff",
        accent2="#ff4ecd",
        positive="#39ff9e",
        negative="#ff5c8a",
        font="system-ui, -apple-system, 'Segoe UI', sans-serif",
        size=14,
        radius=6,
    ),
    "solarized": Theme(
        name="solarized",
        bg="#fdf6e3",
        surface="#eee8d5",
        fg="#073642",
        muted="#586e75",
        border="#c9c4b2",
        accent="#268bd2",
        accent2="#2aa198",
        positive="#859900",
        negative="#dc322f",
        font="system-ui, -apple-system, 'Segoe UI', sans-serif",
        size=14,
    ),
}


def get_theme(name: str) -> Theme:
    """Return a theme by name, raising a helpful KeyError when unknown."""
    try:
        return THEMES[name]
    except KeyError:
        raise KeyError(
            f"Unknown theme '{name}'. Available: {', '.join(theme_names())}"
        ) from None


def theme_names() -> List[str]:
    """Return all available theme names in stable alphabetical order."""
    return sorted(THEMES)
