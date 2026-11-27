"""Shared drawing helpers used by all chart renderers."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .svg import SVGCanvas
from .theme import Theme

__all__ = ["fit_text", "draw_box", "draw_header", "clip_line_to_box", "series_colors"]


def fit_text(text: Any, max_chars: int = 18, max_lines: int = 3) -> List[str]:
    """Wrap a label into a small number of readable lines."""
    raw = str(text).strip() or " "
    chunks: List[str] = []
    current = ""
    for word in raw.split():
        candidate = f"{current} {word}".strip()
        if len(candidate) <= max_chars:
            current = candidate
        else:
            if current:
                chunks.append(current)
            if len(word) > max_chars:
                while len(word) > max_chars:
                    chunks.append(word[:max_chars])
                    word = word[max_chars:]
            current = word
    if current:
        chunks.append(current)
    if len(chunks) > max_lines:
        chunks = chunks[:max_lines]
        last = chunks[-1]
        chunks[-1] = last[: max(1, max_chars - 1)] + "…"
    return chunks or [" "]


def series_colors(theme: Theme, count: int) -> List[str]:
    """Cycle a small palette derived from the active theme."""
    palette = [theme.accent, theme.accent2, theme.positive, theme.negative, theme.muted]
    if count <= 0:
        return []
    return [palette[index % len(palette)] for index in range(count)]


def draw_header(
    canvas: SVGCanvas,
    theme: Theme,
    title: str,
    subtitle: str = "",
) -> None:
    """Paint the background and an editorial title block."""
    canvas.rect(0, 0, canvas.width, canvas.height, fill=theme.bg)
    if title:
        canvas.text(
            32,
            38,
            title,
            fill=theme.fg,
            font_size= theme.size * 1.7,
            font_weight= 700,
            font_family= theme.font,
        )
    if subtitle:
        canvas.text(
            32,
            60,
            subtitle,
            fill=theme.muted,
            font_size= theme.size * 0.82,
            font_family= theme.font,
        )
    canvas.line(32, 72, canvas.width - 32, 72, stroke=theme.border, stroke_width= 1)


def draw_box(
    canvas: SVGCanvas,
    theme: Theme,
    cx: float,
    cy: float,
    width: float,
    height: float,
    label: Any,
    shape: str = "rect",
    fill: Optional[str] = None,
    stroke: Optional[str] = None,
    text_color: Optional[str] = None,
    font_size: Optional[float] = None,
) -> None:
    """Draw a labelled node with an optional diamond or pill shape."""
    left, top = cx - width / 2, cy - height / 2
    body_fill = fill or theme.surface
    edge = stroke or theme.border
    if shape == "diamond":
        points = (
            f"{cx:.2f},{top:.2f} "
            f"{left + width:.2f},{cy:.2f} "
            f"{cx:.2f},{top + height:.2f} "
            f"{left:.2f},{cy:.2f}"
        )
        canvas.polygon(points, fill=body_fill, stroke=edge, stroke_width= theme.stroke)
        text_width = width * 0.62
    elif shape == "circle":
        radius = min(width, height) / 2
        canvas.circle(cx, cy, radius, fill=body_fill, stroke=edge, stroke_width= theme.stroke)
        text_width = width * 0.7
    else:
        canvas.rect(
            left,
            top,
            width,
            height,
            rx=theme.radius,
            fill=body_fill,
            stroke=edge,
            stroke_width= theme.stroke,
        )
        text_width = width - 16

    lines = fit_text(label, max_chars=max(6, int(text_width / (theme.size * 0.62))))
    line_height = theme.size * 1.12
    first_y = cy - (len(lines) - 1) * line_height / 2 + theme.size * 0.34
    canvas.text_block(
        cx,
        first_y,
        lines,
        line_height=line_height,
        fill=text_color or theme.fg,
        font_size= font_size or theme.size * 0.86,
        font_family= theme.font,
        text_anchor= "middle",
    )


def clip_line_to_box(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    half_w: float,
    half_h: float,
) -> Tuple[float, float, float, float]:
    """Trim a segment so it starts and ends on the edge of two boxes."""
    dx, dy = x2 - x1, y2 - y1
    if dx == 0 and dy == 0:
        return x1, y1, x2, y2
    scale_x = half_w / abs(dx) if dx else float("inf")
    scale_y = half_h / abs(dy) if dy else float("inf")
    scale = min(scale_x, scale_y, 1.0)
    return x1 + dx * scale, y1 + dy * scale, x2 - dx * scale, y2 - dy * scale
