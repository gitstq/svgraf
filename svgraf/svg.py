"""Dependency-free SVG primitive builder.

Every attribute value and text node passes through XML escaping, so a
user-supplied label can never inject markup into the generated document.
"""

from __future__ import annotations

from html import escape
from typing import Any, Dict, List, Optional

__all__ = ["xml_escape", "num", "tag", "SVGCanvas"]


def xml_escape(value: Any) -> str:
    """Escape a value for safe inclusion in an SVG attribute or text node."""
    return escape(str(value), quote=True)


def num(value: Any) -> str:
    """Format a coordinate compactly, without trailing zeros or long floats."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        text = f"{value:.2f}".rstrip("0").rstrip(".")
        return "0" if text in ("", "-0") else text
    return str(value)


def tag(
    name: str,
    attrs: Optional[Dict[str, Any]] = None,
    body: str = "",
    self_close: bool = False,
) -> str:
    """Build one SVG/XML element from a name, attributes and inner markup."""
    pieces: List[str] = []
    for key, value in (attrs or {}).items():
        if value is None or value is False:
            continue
        if value is True:
            value = "true"
        attribute = key.replace("_", "-")
        pieces.append(f' {attribute}="{xml_escape(value)}"')
    opening = f"<{name}{''.join(pieces)}"
    if self_close:
        return opening + "/>"
    return opening + ">" + body + f"</{name}>"


class _GroupContext:
    """Context manager that nests subsequently drawn elements inside a <g>."""

    def __init__(self, canvas: "SVGCanvas", attrs: Dict[str, Any]) -> None:
        self._canvas = canvas
        self._attrs = attrs
        self._buffer: List[str] = []

    def __enter__(self) -> "SVGCanvas":
        self._canvas._stack.append(self._buffer)
        return self._canvas

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        self._canvas._stack.pop()
        if exc_type is None:
            self._canvas.add(tag("g", self._attrs, "".join(self._buffer)))
        return False


class SVGCanvas:
    """Accumulates SVG elements and renders a standalone SVG document."""

    def __init__(
        self,
        width: int,
        height: int,
        title: str = "",
        desc: str = "",
    ) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("Canvas width and height must be positive")
        self.width = int(width)
        self.height = int(height)
        self.title = title
        self.desc = desc
        self._defs: List[str] = []
        self._body: List[str] = []
        self._stack: List[List[str]] = [self._body]

    def add(self, markup: str) -> "SVGCanvas":
        """Append raw (already escaped) SVG markup to the current group."""
        self._stack[-1].append(markup)
        return self

    def defs(self, markup: str) -> "SVGCanvas":
        """Register a reusable definition such as a marker or gradient."""
        self._defs.append(markup)
        return self

    def group(self, **attrs: Any) -> _GroupContext:
        """Return a context manager whose children are wrapped in a <g>."""
        return _GroupContext(self, attrs)

    # -- basic shapes -------------------------------------------------

    def rect(self, x: Any, y: Any, w: Any, h: Any, **attrs: Any) -> "SVGCanvas":
        return self.add(
            tag(
                "rect",
                {
                    "x": num(x),
                    "y": num(y),
                    "width": num(w),
                    "height": num(h),
                    **attrs,
                },
            )
        )

    def circle(self, cx: Any, cy: Any, r: Any, **attrs: Any) -> "SVGCanvas":
        return self.add(
            tag("circle", {"cx": num(cx), "cy": num(cy), "r": num(r), **attrs})
        )

    def ellipse(self, cx: Any, cy: Any, rx: Any, ry: Any, **attrs: Any) -> "SVGCanvas":
        return self.add(
            tag(
                "ellipse",
                {"cx": num(cx), "cy": num(cy), "rx": num(rx), "ry": num(ry), **attrs},
            )
        )

    def line(self, x1: Any, y1: Any, x2: Any, y2: Any, **attrs: Any) -> "SVGCanvas":
        return self.add(
            tag(
                "line",
                {"x1": num(x1), "y1": num(y1), "x2": num(x2), "y2": num(y2), **attrs},
            )
        )

    def polyline(self, points: Any, **attrs: Any) -> "SVGCanvas":
        return self.add(tag("polyline", {"points": points, **attrs}))

    def polygon(self, points: Any, **attrs: Any) -> "SVGCanvas":
        return self.add(tag("polygon", {"points": points, **attrs}))

    def path(self, d: str, **attrs: Any) -> "SVGCanvas":
        return self.add(tag("path", {"d": d, **attrs}))

    # -- text ---------------------------------------------------------

    def text(self, x: Any, y: Any, content: Any, **attrs: Any) -> "SVGCanvas":
        """Draw a single escaped text node."""
        return self.add(
            tag(
                "text",
                {"x": num(x), "y": num(y), **attrs},
                xml_escape(content),
            )
        )

    def text_block(
        self,
        x: Any,
        y: Any,
        lines: List[str],
        line_height: Any = 16,
        **attrs: Any,
    ) -> "SVGCanvas":
        """Draw multiple escaped lines using <tspan> children."""
        body = ""
        for index, line in enumerate(lines):
            tspan_attrs: Dict[str, Any] = {"x": num(x)}
            if index == 0:
                tspan_attrs["dy"] = 0
            else:
                tspan_attrs["dy"] = num(line_height)
            body += tag("tspan", tspan_attrs, xml_escape(line))
        return self.add(
            tag("text", {"x": num(x), "y": num(y), **attrs}, body)
        )

    # -- reusable definitions ----------------------------------------

    def arrow_marker(self, marker_id: str, color: str) -> str:
        """Register a small arrowhead marker and return its url(#id) reference."""
        self.defs(
            tag(
                "marker",
                {
                    "id": marker_id,
                    "viewBox": "0 0 10 10",
                    "refX": 9,
                    "refY": 5,
                    "markerWidth": 6,
                    "markerHeight": 6,
                    "orient": "auto-start-reverse",
                },
                tag(
                    "path",
                    {"d": "M 0 0 L 10 5 L 0 10 z", "fill": color},
                ),
            )
        )
        return f"url(#{marker_id})"

    # -- output -------------------------------------------------------

    def render(self) -> str:
        """Render the complete, self-contained SVG document."""
        title_id = "svgraf-title"
        desc_id = "svgraf-desc"
        head = [
            '<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{num(self.width)}" height="{num(self.height)}" '
            f'viewBox="0 0 {num(self.width)} {num(self.height)}" '
            'role="img" '
            f'aria-labelledby="{title_id} {desc_id}">',
            tag("title", {"id": title_id}, xml_escape(self.title or "svgraf chart")),
            tag("desc", {"id": desc_id}, xml_escape(self.desc or "Generated by svgraf")),
        ]
        if self._defs:
            head.append(tag("defs", None, "".join(self._defs)))
        head.extend(self._body)
        head.append("</svg>")
        return "\n".join(head)
