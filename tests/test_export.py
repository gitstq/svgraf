"""Tests for export formats and the public API."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from svgraf import ChartSpec, export, render_json, to_html
from svgraf.templates import SAMPLES


class TestExport(unittest.TestCase):
    def test_render_json(self) -> None:
        svg = render_json(SAMPLES["bar"])
        self.assertTrue(svg.startswith("<svg"))

    def test_svg_and_html_export(self) -> None:
        spec = ChartSpec.from_dict(SAMPLES["line"])
        with tempfile.TemporaryDirectory() as directory:
            svg_path = export(spec, Path(directory) / "chart.svg")
            html_path = export(spec, Path(directory) / "chart.html")
            self.assertIn("<svg", svg_path.read_text(encoding="utf-8"))
            page = html_path.read_text(encoding="utf-8")
            self.assertIn("<!doctype html>", page)
            self.assertIn("<svg", page)

    def test_format_override(self) -> None:
        spec = ChartSpec.from_dict(SAMPLES["kanban"])
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "chart.txt"
            export(spec, target, fmt="html")
            self.assertIn("<!doctype html>", target.read_text(encoding="utf-8"))

    def test_html_escapes_title(self) -> None:
        page = to_html("<svg></svg>", '<b>title</b>')
        self.assertNotIn("<b>title</b>", page)
        self.assertIn("&lt;b&gt;title&lt;/b&gt;", page)

    def test_unsupported_format(self) -> None:
        spec = ChartSpec.from_dict(SAMPLES["pie"])
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                export(spec, Path(directory) / "chart.pdf")


if __name__ == "__main__":
    unittest.main()
