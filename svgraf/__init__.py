"""svgraf - zero-dependency, deterministic SVG chart generation.

Example::

    from svgraf import ChartSpec, render

    spec = ChartSpec.from_dict({
        "type": "flowchart",
        "title": "Pipeline",
        "data": {
            "nodes": [{"id": "a", "label": "Start"}, {"id": "b", "label": "End"}],
            "edges": [{"from": "a", "to": "b"}],
        },
    })
    svg = render(spec)
"""

from __future__ import annotations

from .render import export, render, render_json, to_html, validate
from .spec import SUPPORTED_TYPES, ChartSpec
from .theme import THEMES, Theme, get_theme, theme_names

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "ChartSpec",
    "SUPPORTED_TYPES",
    "Theme",
    "THEMES",
    "get_theme",
    "theme_names",
    "render",
    "render_json",
    "render_svg",
    "to_html",
    "export",
    "validate",
]


def render_svg(spec: ChartSpec) -> str:
    """Alias of :func:`render` for callers that prefer an explicit name."""
    return render(spec)
