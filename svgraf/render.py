"""Public rendering, export and validation API."""

from __future__ import annotations

import html
from pathlib import Path
from typing import Any, Dict, Optional, Union

from .charts import RENDERERS, render_svg
from .spec import ChartSpec
from .theme import get_theme

__all__ = ["render", "render_json", "to_html", "export", "validate"]


def validate(spec: ChartSpec) -> None:
    """Raise a descriptive ValueError when a specification is invalid."""
    errors = spec.validate()
    if errors:
        raise ValueError("Invalid chart specification:\n  - " + "\n  - ".join(errors))


def render(spec: ChartSpec) -> str:
    """Validate a specification and render it to a standalone SVG document."""
    validate(spec)
    if spec.type not in RENDERERS:
        raise ValueError(f"No renderer registered for chart type '{spec.type}'")
    return render_svg(spec, get_theme(spec.theme))


def render_json(raw: Dict[str, Any]) -> str:
    """Parse a raw JSON object and render it to SVG."""
    return render(ChartSpec.from_dict(raw))


def to_html(svg: str, title: str = "svgraf chart") -> str:
    """Wrap an SVG document in a self-contained, responsive HTML page."""
    safe_title = html.escape(title)
    return (
        "<!doctype html>\n"
        '<html lang="zh-CN">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{safe_title}</title>\n"
        "<style>\n"
        "  html, body { margin: 0; padding: 24px; background: #fff; }\n"
        "  .svgraf-wrap { max-width: 1440px; margin: 0 auto; }\n"
        "  svg { display: block; width: 100%; height: auto; }\n"
        "</style>\n"
        "</head>\n"
        "<body>\n"
        '<div class="svgraf-wrap">\n'
        f"{svg}\n"
        "</div>\n"
        "</body>\n"
        "</html>\n"
    )


def _write_png(svg: str, output: Union[str, Path]) -> None:
    """Rasterise SVG via the optional cairosvg extra."""
    try:
        import cairosvg  # type: ignore
    except ImportError:
        raise RuntimeError(
            "PNG export requires the optional extra: pip install 'svgraf[png]'"
        ) from None
    cairosvg.svg2png(bytestring=svg.encode("utf-8"), write_to=str(output))


def export(
    spec: ChartSpec,
    output: Union[str, Path],
    fmt: Optional[str] = None,
) -> Path:
    """Render a spec and write it to ``output`` in svg, html or png format."""
    target = Path(output)
    format_name = (fmt or target.suffix.lstrip(".") or "svg").lower()
    if format_name == "htm":
        format_name = "html"

    svg = render(spec)
    target.parent.mkdir(parents=True, exist_ok=True)

    if format_name == "svg":
        target.write_text(svg, encoding="utf-8")
    elif format_name == "html":
        target.write_text(to_html(svg, spec.title or "svgraf chart"), encoding="utf-8")
    elif format_name == "png":
        _write_png(svg, target)
    else:
        raise ValueError(f"Unsupported export format '{format_name}'. Use svg, html or png")
    return target
