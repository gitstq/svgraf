"""Renderer registry that joins diagram and data-visualisation renderers."""

from __future__ import annotations

from typing import Any, Callable, Dict

from .charts_data import RENDERERS as DATA_RENDERERS
from .charts_diagram import RENDERERS as DIAGRAM_RENDERERS
from .spec import ChartSpec
from .theme import Theme
from .svg import SVGCanvas

__all__ = ["RENDERERS", "render_svg"]

RENDERERS: Dict[str, Callable[[ChartSpec, Theme], SVGCanvas]] = {
    **DIAGRAM_RENDERERS,
    **DATA_RENDERERS,
}


def render_svg(spec: ChartSpec, theme: Theme) -> str:
    """Dispatch a validated specification to its renderer and return SVG text."""
    renderer = RENDERERS.get(spec.type)
    if renderer is None:
        raise ValueError(f"No renderer registered for chart type '{spec.type}'")
    return renderer(spec, theme).render()
