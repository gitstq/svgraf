"""Structural and diagram chart renderers."""

from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Tuple

from .draw import clip_line_to_box, draw_box, draw_header, fit_text
from .layout import grid_layout, layered_layout, radial_layout, tree_layout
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


def _shift_y(positions: Dict[str, Tuple[float, float]], offset: float) -> Dict[str, Tuple[float, float]]:
    return {key: (x, y + offset) for key, (x, y) in positions.items()}


def render_flowchart(spec: ChartSpec, theme: Theme) -> SVGCanvas:
    """Render a directed flowchart with automatic left-to-right layering."""
    canvas = _canvas(spec, theme, "FLOWCHART")
    nodes = spec.data["nodes"]
    edges = spec.data["edges"]
    positions, node_w, node_h = layered_layout(nodes, edges, spec.width, spec.height - CONTENT_TOP)
    positions = _shift_y(positions, CONTENT_TOP)

    arrow = canvas.arrow_marker("svgraf-arrow", theme.accent)
    half_w, half_h = node_w / 2, node_h / 2
    for edge in edges:
        source, target = str(edge["from"]), str(edge["to"])
        if source not in positions or target not in positions:
            continue
        x1, y1 = positions[source]
        x2, y2 = positions[target]
        sx, sy, ex, ey = clip_line_to_box(x1, y1, x2, y2, half_w, half_h)
        canvas.line(
            sx, sy, ex, ey,
            stroke=theme.muted,
            stroke_width= 1.4,
            marker_end= arrow,
        )
        if edge.get("label"):
            canvas.text(
                (sx + ex) / 2, (sy + ey) / 2 - 6, edge["label"],
                fill=theme.muted,
                font_size= theme.size * 0.72,
                font_family= theme.font,
                text_anchor= "middle",
            )

    for node in nodes:
        node_id = str(node["id"])
        if node_id not in positions:
            continue
        x, y = positions[node_id]
        draw_box(
            canvas, theme, x, y, node_w, node_h, node["label"],
            shape=str(node.get("shape", "rect")),
            fill=theme.accent if node.get("highlight") else theme.surface,
            stroke=theme.accent if node.get("highlight") else theme.border,
            text_color=theme.bg if node.get("highlight") else theme.fg,
        )
    return canvas


def render_tree(spec: ChartSpec, theme: Theme) -> SVGCanvas:
    """Render a top-down rooted tree derived from parent references."""
    canvas = _canvas(spec, theme, "TREE")
    nodes = spec.data["nodes"]
    positions, edges, node_w, node_h = tree_layout(nodes, spec.width, spec.height - CONTENT_TOP)
    positions = _shift_y(positions, CONTENT_TOP)
    by_id = {str(node["id"]): node for node in nodes}

    for parent, child in edges:
        if parent not in positions or child not in positions:
            continue
        px, py = positions[parent]
        cx, cy = positions[child]
        mid_y = py + (cy - py) / 2
        canvas.path(
            f"M {px:.2f} {py + node_h / 2:.2f} "
            f"V {mid_y:.2f} H {cx:.2f} V {cy - node_h / 2:.2f}",
            fill="none",
            stroke=theme.border,
            stroke_width= 1.2,
        )

    for node_id, (x, y) in positions.items():
        draw_box(
            canvas, theme, x, y, node_w, node_h, by_id[node_id]["label"],
            fill=theme.surface,
            stroke=theme.accent if node_id in {p for p, _ in edges} else theme.border,
        )
    return canvas


def render_org(spec: ChartSpec, theme: Theme) -> SVGCanvas:
    """Render an organisation chart (tree layout with pill-shaped nodes)."""
    canvas = _canvas(spec, theme, "ORG CHART")
    nodes = spec.data["nodes"]
    positions, edges, node_w, node_h = tree_layout(nodes, spec.width, spec.height - CONTENT_TOP)
    positions = _shift_y(positions, CONTENT_TOP)
    by_id = {str(node["id"]): node for node in nodes}

    for parent, child in edges:
        if parent not in positions or child not in positions:
            continue
        px, py = positions[parent]
        cx, cy = positions[child]
        mid_y = py + (cy - py) / 2
        canvas.path(
            f"M {px:.2f} {py + node_h / 2:.2f} V {mid_y:.2f} "
            f"H {cx:.2f} V {cy - node_h / 2:.2f}",
            fill="none",
            stroke=theme.border,
            stroke_width= 1.2,
        )

    for node_id, (x, y) in positions.items():
        canvas.rect(
            x - node_w / 2, y - node_h / 2, node_w, node_h,
            rx=node_h / 2,
            fill=theme.accent if not by_id[node_id].get("parent") else theme.surface,
            stroke=theme.accent,
            stroke_width= theme.stroke,
        )
        draw_box(
            canvas, theme, x, y, node_w * 0.94, node_h * 0.82,
            by_id[node_id]["label"],
            fill="none" if not by_id[node_id].get("parent") else theme.surface,
            stroke="none" if not by_id[node_id].get("parent") else theme.border,
            text_color=theme.bg if not by_id[node_id].get("parent") else theme.fg,
        )
    return canvas


def render_mindmap(spec: ChartSpec, theme: Theme) -> SVGCanvas:
    """Render a radial mind map with curved connectors."""
    canvas = _canvas(spec, theme, "MIND MAP")
    nodes = spec.data["nodes"]
    positions, edges = radial_layout(nodes, spec.width, spec.height - CONTENT_TOP)
    positions = _shift_y(positions, CONTENT_TOP)
    by_id = {str(node["id"]): node for node in nodes}

    for parent, child in edges:
        if parent not in positions or child not in positions:
            continue
        px, py = positions[parent]
        cx, cy = positions[child]
        canvas.path(
            f"M {px:.2f} {py:.2f} Q {(px + cx) / 2:.2f} {py:.2f} {cx:.2f} {cy:.2f}",
            fill="none",
            stroke=theme.border,
            stroke_width= 1.4,
        )

    for node_id, (x, y) in positions.items():
        is_root = node_id not in {c for _, c in edges}
        radius = 34 if is_root else 24
        canvas.ellipse(
            x, y, radius * 1.5, radius,
            fill=theme.accent if is_root else theme.surface,
            stroke=theme.accent,
            stroke_width= theme.stroke,
        )
        lines = fit_text(by_id[node_id]["label"], max_chars=12, max_lines=2)
        canvas.text_block(
            x, y - (len(lines) - 1) * 7 + 4, lines, line_height=14,
            fill=theme.bg if is_root else theme.fg,
            font_size= theme.size * 0.8,
            font_family= theme.font,
            text_anchor= "middle",
        )
    return canvas


def render_sequence(spec: ChartSpec, theme: Theme) -> SVGCanvas:
    """Render a UML-style sequence diagram with lifelines and messages."""
    canvas = _canvas(spec, theme, "SEQUENCE")
    actors = spec.data["actors"]
    messages = spec.data["messages"]
    arrow = canvas.arrow_marker("svgraf-seq-arrow", theme.accent)
    left_margin, right_margin = 96, 48
    span = spec.width - left_margin - right_margin
    positions: Dict[str, float] = {}
    for index, actor in enumerate(actors):
        x = left_margin + (span * index / max(len(actors) - 1, 1) if len(actors) > 1 else span / 2)
        positions[str(actor["id"])] = x
        canvas.rect(
            x - 60, CONTENT_TOP + 8, 120, 38,
            rx=theme.radius,
            fill=theme.surface,
            stroke=theme.accent,
            stroke_width= theme.stroke,
        )
        canvas.text(
            x, CONTENT_TOP + 32, actor["label"],
            fill=theme.fg,
            font_size= theme.size * 0.85,
            font_family= theme.font,
            text_anchor= "middle",
        )
        canvas.line(
            x, CONTENT_TOP + 46, x, spec.height - 40,
            stroke=theme.border,
            stroke_width= 1,
            stroke_dasharray= "4 5",
        )

    usable = spec.height - CONTENT_TOP - 110
    step = usable / max(len(messages), 1)
    for index, message in enumerate(messages):
        y = CONTENT_TOP + 76 + index * step + step / 2
        source, target = str(message["from"]), str(message["to"])
        if source not in positions or target not in positions:
            continue
        x1, x2 = positions[source], positions[target]
        direction = 1 if x2 >= x1 else -1
        start_x, end_x = x1 + direction * 4, x2 - direction * 6
        canvas.line(
            start_x, y, end_x, y,
            stroke=theme.accent,
            stroke_width= 1.6,
            marker_end= arrow,
        )
        canvas.text(
            (x1 + x2) / 2, y - 8, message["label"],
            fill=theme.fg,
            font_size= theme.size * 0.8,
            font_family= theme.font,
            text_anchor= "middle",
        )
    return canvas


def render_state(spec: ChartSpec, theme: Theme) -> SVGCanvas:
    """Render a state machine with labelled transitions."""
    canvas = _canvas(spec, theme, "STATE MACHINE")
    states = spec.data["states"]
    transitions = spec.data["transitions"]
    arrow = canvas.arrow_marker("svgraf-state-arrow", theme.accent2)
    positions_list = grid_layout(len(states), spec.width, spec.height - CONTENT_TOP)
    positions = {
        str(state["id"]): (x, y + CONTENT_TOP)
        for state, (x, y) in zip(states, positions_list)
    }
    box_w, box_h = 132, 50

    for transition in transitions:
        source, target = str(transition["from"]), str(transition["to"])
        if source not in positions or target not in positions:
            continue
        x1, y1 = positions[source]
        x2, y2 = positions[target]
        sx, sy, ex, ey = clip_line_to_box(x1, y1, x2, y2, box_w / 2, box_h / 2)
        canvas.line(
            sx, sy, ex, ey,
            stroke=theme.accent2,
            stroke_width= 1.4,
            marker_end= arrow,
        )
        if transition.get("label"):
            canvas.text(
                (sx + ex) / 2, (sy + ey) / 2 - 6, transition["label"],
                fill=theme.muted,
                font_size= theme.size * 0.7,
                font_family= theme.font,
                text_anchor= "middle",
            )

    for state in states:
        node_id = str(state["id"])
        x, y = positions[node_id]
        if state.get("initial"):
            canvas.circle(x - box_w / 2 - 18, y, 7, fill=theme.fg)
            canvas.line(
                x - box_w / 2 - 11, y, x - box_w / 2, y,
                stroke=theme.fg,
                stroke_width= 1.4,
            )
        draw_box(
            canvas, theme, x, y, box_w, box_h, state["label"],
            shape="circle" if state.get("final") else "rect",
            fill=theme.accent if state.get("initial") else theme.surface,
            stroke=theme.accent,
            text_color=theme.bg if state.get("initial") else theme.fg,
        )
    return canvas


def render_timeline(spec: ChartSpec, theme: Theme) -> SVGCanvas:
    """Render a horizontal timeline with alternating event labels."""
    canvas = _canvas(spec, theme, "TIMELINE")
    events = spec.data["events"]
    axis_y = (CONTENT_TOP + spec.height) / 2
    canvas.line(
        64, axis_y, spec.width - 64, axis_y,
        stroke=theme.border,
        stroke_width= 2,
    )
    span = spec.width - 160
    for index, event in enumerate(events):
        x = 80 + span * index / max(len(events) - 1, 1)
        above = index % 2 == 0
        canvas.circle(x, axis_y, 7, fill=theme.accent, stroke=theme.bg, stroke_width= 2)
        label_y = axis_y - 24 if above else axis_y + 30
        canvas.text(
            x, label_y, event["label"],
            fill=theme.fg,
            font_size= theme.size * 0.9,
            font_weight= 600,
            font_family= theme.font,
            text_anchor= "middle",
        )
        if event.get("date"):
            canvas.text(
                x, label_y + 16 if above else label_y + 16,
                event["date"],
                fill=theme.muted,
                font_size= theme.size * 0.75,
                font_family= theme.font,
                text_anchor= "middle",
            )
        if event.get("description"):
            canvas.text(
                x, label_y + 32 if above else label_y + 32,
                str(event["description"])[:46],
                fill=theme.muted,
                font_size= theme.size * 0.72,
                font_family= theme.font,
                text_anchor= "middle",
            )
        canvas.line(
            x, axis_y + (10 if above else -10),
            x, axis_y - 12 if above else axis_y + 12,
            stroke=theme.border,
            stroke_width= 1,
        )
    return canvas


def _ordinal(value: Any) -> float:
    """Convert an ISO date or plain number into a comparable scalar."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    text = str(value)
    try:
        return float(date.fromisoformat(text).toordinal())
    except ValueError:
        try:
            return float(text)
        except ValueError:
            return 0.0


def render_gantt(spec: ChartSpec, theme: Theme) -> SVGCanvas:
    """Render a Gantt chart with a proportional time axis."""
    canvas = _canvas(spec, theme, "GANTT")
    tasks = spec.data["tasks"]
    left = 190
    right = spec.width - 48
    top = CONTENT_TOP + 40
    bottom = spec.height - 56
    plot_w = right - left
    row_h = (bottom - top) / len(tasks)

    starts = [_ordinal(task["start"]) for task in tasks]
    ends = [_ordinal(task["end"]) for task in tasks]
    domain_min, domain_max = min(starts), max(ends)
    if domain_max == domain_min:
        domain_max = domain_min + 1

    for tick in range(6):
        x = left + plot_w * tick / 5
        canvas.line(x, top - 8, x, bottom, stroke=theme.border, stroke_width= 1)
        value = domain_min + (domain_max - domain_min) * tick / 5
        canvas.text(
            x, top - 16, str(int(value)) if value.is_integer() else f"{value:.1f}",
            fill=theme.muted,
            font_size= theme.size * 0.7,
            font_family= theme.font,
            text_anchor= "middle",
        )

    for index, task in enumerate(tasks):
        y = top + index * row_h + row_h / 2
        canvas.text(
            32, y + 4, str(task["name"]),
            fill=theme.fg,
            font_size= theme.size * 0.85,
            font_family= theme.font,
        )
        x1 = left + plot_w * (starts[index] - domain_min) / (domain_max - domain_min)
        x2 = left + plot_w * (ends[index] - domain_min) / (domain_max - domain_min)
        bar_h = min(28, row_h * 0.58)
        color = [theme.accent, theme.accent2, theme.positive, theme.negative][index % 4]
        canvas.rect(
            x1, y - bar_h / 2, max(x2 - x1, 4), bar_h,
            rx=3,
            fill=color,
            opacity=0.85,
        )
        span_text = f"{task['start']} → {task['end']}"
        if x2 - x1 > 130:
            canvas.text(
                x1 + 10, y + 4, span_text,
                fill=theme.bg,
                font_size= theme.size * 0.7,
                font_family= theme.font,
            )
    return canvas


RENDERERS = {
    "flowchart": render_flowchart,
    "tree": render_tree,
    "org": render_org,
    "mindmap": render_mindmap,
    "sequence": render_sequence,
    "state": render_state,
    "timeline": render_timeline,
    "gantt": render_gantt,
}
