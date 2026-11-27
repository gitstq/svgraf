"""Data visualisation chart renderers."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple

from .draw import draw_header, fit_text, series_colors
from .layout import linear_scale
from .spec import ChartSpec
from .svg import SVGCanvas
from .theme import Theme

__all__ = ["RENDERERS"]

CONTENT_TOP = 96


def _canvas(spec: ChartSpec, theme: Theme, kind: str) -> SVGCanvas:
    canvas = SVGCanvas(spec.width, spec.height, spec.title, f"{kind} chart by svgraf")
    subtitle = f"{kind}  ·  {theme.name}  ·  {spec.width}×{spec.height}"
    draw_header(canvas, theme, spec.title, subtitle)
    return canvas


def _hex_rgb(color: str) -> Tuple[int, int, int]:
    """Parse a #rrggbb colour into an RGB tuple."""
    value = color.lstrip("#")
    if len(value) != 6:
        return 0, 0, 0
    return int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)


def _mix(first: str, second: str, ratio: float) -> str:
    """Linearly interpolate between two hex colours."""
    ratio = max(0.0, min(1.0, ratio))
    a, b = _hex_rgb(first), _hex_rgb(second)
    channels = [round(a[i] + (b[i] - a[i]) * ratio) for i in range(3)]
    return "#{:02x}{:02x}{:02x}".format(*channels)


def _legend(
    canvas: SVGCanvas,
    theme: Theme,
    labels: List[str],
    colors: List[str],
    x: float,
    y: float,
) -> None:
    """Draw a compact colour legend."""
    for index, label in enumerate(labels):
        row_y = y + index * 22
        canvas.rect(x, row_y - 9, 12, 12, rx=2, fill=colors[index])
        canvas.text(
            x + 20, row_y + 1, label,
            fill=theme.fg,
            font_size= theme.size * 0.76,
            font_family= theme.font,
        )


def _axes(
    canvas: SVGCanvas,
    theme: Theme,
    left: float,
    right: float,
    top: float,
    bottom: float,
    vmin: float,
    vmax: float,
) -> None:
    """Draw a horizontal grid and its value labels."""
    for tick in range(6):
        y = bottom - (bottom - top) * tick / 5
        value = vmin + (vmax - vmin) * tick / 5
        canvas.line(left, y, right, y, stroke=theme.border, stroke_width= 1)
        canvas.text(
            left - 10, y + 4, f"{value:g}",
            fill=theme.muted,
            font_size= theme.size * 0.7,
            font_family= theme.font,
            text_anchor= "end",
        )


def render_bar(spec: ChartSpec, theme: Theme) -> SVGCanvas:
    """Render a grouped bar chart from categories and named series."""
    canvas = _canvas(spec, theme, "BAR CHART")
    categories, series = spec.data["categories"], spec.data["series"]
    left, right = 78.0, spec.width - 32.0
    top, bottom = CONTENT_TOP + 48.0, spec.height - 72.0
    values = [value for item in series for value in item["values"]]
    vmin, vmax = min(values + [0]), max(values + [0])
    if vmax == vmin:
        vmax = vmin + 1
    _axes(canvas, theme, left, right, top, bottom, vmin, vmax)

    colors = series_colors(theme, len(series))
    group_w = (right - left) / len(categories)
    bar_w = group_w * 0.68 / len(series)
    zero_y = bottom - linear_scale(0, vmin, vmax, 0, bottom - top)

    for group_index, category in enumerate(categories):
        group_x = left + group_index * group_w
        for series_index, item in enumerate(series):
            value = item["values"][group_index]
            value_y = bottom - linear_scale(value, vmin, vmax, 0, bottom - top)
            x = group_x + group_w * 0.16 + series_index * bar_w
            canvas.rect(
                x, min(zero_y, value_y), bar_w * 0.9, max(abs(value_y - zero_y), 1),
                rx=2,
                fill=colors[series_index],
                opacity=0.9,
            )
        canvas.text(
            group_x + group_w / 2, bottom + 22, str(category),
            fill=theme.fg,
            font_size= theme.size * 0.76,
            font_family= theme.font,
            text_anchor= "middle",
        )

    _legend(canvas, theme, [str(s["name"]) for s in series], colors, spec.width - 180, CONTENT_TOP + 8)
    return canvas


def render_line(spec: ChartSpec, theme: Theme) -> SVGCanvas:
    """Render a multi-series line chart with markers and a legend."""
    canvas = _canvas(spec, theme, "LINE CHART")
    categories, series = spec.data["categories"], spec.data["series"]
    left, right = 78.0, spec.width - 32.0
    top, bottom = CONTENT_TOP + 48.0, spec.height - 72.0
    values = [value for item in series for value in item["values"]]
    vmin, vmax = min(values + [0]), max(values + [0])
    if vmax == vmin:
        vmax = vmin + 1
    _axes(canvas, theme, left, right, top, bottom, vmin, vmax)

    colors = series_colors(theme, len(series))
    for series_index, item in enumerate(series):
        points: List[Tuple[float, float]] = []
        for index, value in enumerate(item["values"]):
            x = left + (right - left) * index / max(len(categories) - 1, 1)
            y = bottom - linear_scale(value, vmin, vmax, 0, bottom - top)
            points.append((x, y))
        canvas.polyline(
            " ".join(f"{x:.2f},{y:.2f}" for x, y in points),
            fill="none",
            stroke=colors[series_index],
            stroke_width= 2,
            stroke_linejoin= "round",
        )
        for x, y in points:
            canvas.circle(x, y, 3.5, fill=colors[series_index], stroke=theme.bg, stroke_width= 1)

    for index, category in enumerate(categories):
        x = left + (right - left) * index / max(len(categories) - 1, 1)
        canvas.text(
            x, bottom + 22, str(category),
            fill=theme.fg,
            font_size= theme.size * 0.76,
            font_family= theme.font,
            text_anchor= "middle",
        )

    _legend(canvas, theme, [str(s["name"]) for s in series], colors, spec.width - 180, CONTENT_TOP + 8)
    return canvas


def render_pie(spec: ChartSpec, theme: Theme) -> SVGCanvas:
    """Render a pie chart with proportional slices and a value legend."""
    canvas = _canvas(spec, theme, "PIE CHART")
    items = spec.data["items"]
    total = sum(float(item["value"]) for item in items)
    cx, cy = spec.width * 0.34, (CONTENT_TOP + spec.height) / 2
    radius = min((spec.height - CONTENT_TOP - 80) / 2, spec.width * 0.24)
    colors = series_colors(theme, len(items))

    canvas.circle(cx, cy, radius, fill=theme.surface, stroke=theme.border, stroke_width= 1)
    angle = -math.pi / 2
    if total > 0:
        for index, item in enumerate(items):
            fraction = float(item["value"]) / total
            if fraction <= 0:
                continue
            end = angle + 2 * math.pi * fraction
            x1, y1 = cx + radius * math.cos(angle), cy + radius * math.sin(angle)
            x2, y2 = cx + radius * math.cos(end), cy + radius * math.sin(end)
            large = 1 if fraction > 0.5 else 0
            canvas.path(
                f"M {cx:.2f} {cy:.2f} L {x1:.2f} {y1:.2f} "
                f"A {radius:.2f} {radius:.2f} 0 {large} 1 {x2:.2f} {y2:.2f} Z",
                fill=colors[index],
                stroke=theme.bg,
                stroke_width= 2,
            )
            angle = end

    legend_x = spec.width * 0.64
    labels = [
        f"{item['label']}  ({item['value']})" for item in items
    ]
    _legend(canvas, theme, labels, colors, legend_x, CONTENT_TOP + 72)
    return canvas


def render_quadrant(spec: ChartSpec, theme: Theme) -> SVGCanvas:
    """Render a two-axis quadrant chart with labelled points."""
    canvas = _canvas(spec, theme, "QUADRANT")
    points = spec.data["points"]
    size = min(spec.width - 180, spec.height - CONTENT_TOP - 110)
    x0, y0 = (spec.width - size) / 2, CONTENT_TOP + 44
    mid_x, mid_y = x0 + size / 2, y0 + size / 2

    canvas.rect(x0, y0, size / 2, size / 2, fill=theme.surface, opacity=0.35)
    canvas.rect(mid_x, mid_y, size / 2, size / 2, fill=theme.surface, opacity=0.35)
    canvas.line(mid_x, y0, mid_x, y0 + size, stroke=theme.border, stroke_width= 1.5)
    canvas.line(x0, mid_y, x0 + size, mid_y, stroke=theme.border, stroke_width= 1.5)

    labels = spec.data.get("quadrants", {})
    corner_labels = [
        (x0 + 12, y0 + 20, labels.get("topLeft", "QUALITY")),
        (x0 + size - 12, y0 + 20, labels.get("topRight", "PRIORITY")),
        (x0 + 12, y0 + size - 12, labels.get("bottomLeft", "LOW")),
        (x0 + size - 12, y0 + size - 12, labels.get("bottomRight", "NEXT")),
    ]
    for x, y, text in corner_labels:
        canvas.text(
            x, y, str(text),
            fill=theme.muted,
            font_size= theme.size * 0.7,
            font_family= theme.font,
            text_anchor= "start" if x < mid_x else "end",
        )

    xs = [float(point["x"]) for point in points]
    ys = [float(point["y"]) for point in points]
    xmin, xmax, ymin, ymax = min(xs), max(xs), min(ys), max(ys)
    if xmax == xmin:
        xmax += 1
    if ymax == ymin:
        ymax += 1

    for index, point in enumerate(points):
        px = linear_scale(float(point["x"]), xmin, xmax, x0 + 22, x0 + size - 22)
        py = y0 + size - 22 - linear_scale(float(point["y"]), ymin, ymax, 0, size - 44)
        color = series_colors(theme, len(points))[index]
        canvas.circle(px, py, 7, fill=color, stroke=theme.bg, stroke_width= 2)
        canvas.text(
            px + 12, py + 4, str(point["label"]),
            fill=theme.fg,
            font_size= theme.size * 0.78,
            font_family= theme.font,
        )
    return canvas


def render_heatmap(spec: ChartSpec, theme: Theme) -> SVGCanvas:
    """Render a numeric matrix as a colour-coded heatmap."""
    canvas = _canvas(spec, theme, "HEATMAP")
    rows, columns, matrix = spec.data["rows"], spec.data["columns"], spec.data["values"]
    left, top = 132.0, CONTENT_TOP + 52.0
    cell_w = (spec.width - left - 40) / len(columns)
    cell_h = (spec.height - top - 64) / len(rows)
    flat = [value for row in matrix for value in row]
    vmin, vmax = min(flat), max(flat)

    for row_index, row in enumerate(matrix):
        row_label = rows[row_index] if row_index < len(rows) else str(row_index)
        canvas.text(
            left - 14, top + (row_index + 0.5) * cell_h + 4, str(row_label),
            fill=theme.fg,
            font_size= theme.size * 0.78,
            font_family= theme.font,
            text_anchor= "end",
        )
        for col_index, value in enumerate(row):
            ratio = (value - vmin) / (vmax - vmin) if vmax != vmin else 0.5
            color = _mix(theme.surface, theme.accent, ratio)
            x = left + col_index * cell_w + 2
            y = top + row_index * cell_h + 2
            canvas.rect(
                x, y, max(cell_w - 4, 1), max(cell_h - 4, 1),
                rx=2,
                fill=color,
                stroke=theme.border,
                stroke_width= 0.6,
            )
            canvas.text(
                x + (cell_w - 4) / 2, y + (cell_h - 4) / 2 + 4, f"{value:g}",
                fill=theme.fg if ratio < 0.6 else theme.bg,
                font_size= theme.size * 0.72,
                font_family= theme.font,
                text_anchor= "middle",
            )

    for col_index, column in enumerate(columns):
        canvas.text(
            left + (col_index + 0.5) * cell_w, top + len(rows) * cell_h + 22, str(column),
            fill=theme.fg,
            font_size= theme.size * 0.76,
            font_family= theme.font,
            text_anchor= "middle",
        )
    return canvas


def render_kanban(spec: ChartSpec, theme: Theme) -> SVGCanvas:
    """Render a Kanban board with columns and stacked cards."""
    canvas = _canvas(spec, theme, "KANBAN")
    columns = spec.data["columns"]
    margin, gap = 48.0, 16.0
    col_w = (spec.width - 2 * margin - gap * (len(columns) - 1)) / len(columns)
    top = CONTENT_TOP + 24.0
    board_h = spec.height - top - 40

    for index, column in enumerate(columns):
        x = margin + index * (col_w + gap)
        canvas.rect(
            x, top, col_w, board_h,
            rx=theme.radius,
            fill=theme.surface,
            stroke=theme.border,
            stroke_width= 1,
        )
        canvas.text(
            x + 16, top + 30, str(column["title"]),
            fill=theme.fg,
            font_size= theme.size * 0.95,
            font_weight= 600,
            font_family= theme.font,
        )
        canvas.line(x + 14, top + 42, x + col_w - 14, top + 42, stroke=theme.border, stroke_width= 1)

        for card_index, item in enumerate(column.get("items", [])):
            card_y = top + 56 + card_index * 68
            if card_y + 58 > top + board_h:
                break
            canvas.rect(
                x + 12, card_y, col_w - 24, 56,
                rx=theme.radius,
                fill=theme.bg,
                stroke=theme.border,
                stroke_width= 1,
            )
            canvas.rect(x + 12, card_y, 3, 56, fill=theme.accent)
            lines = fit_text(item, max_chars=max(8, int((col_w - 52) / (theme.size * 0.58))), max_lines=2)
            canvas.text_block(
                x + 24, card_y + 24, lines, line_height=15,
                fill=theme.fg,
                font_size= theme.size * 0.78,
                font_family= theme.font,
            )
    return canvas


RENDERERS = {
    "bar": render_bar,
    "line": render_line,
    "pie": render_pie,
    "quadrant": render_quadrant,
    "heatmap": render_heatmap,
    "kanban": render_kanban,
}
