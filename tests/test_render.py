"""Tests for rendering determinism, validity and safety."""

from __future__ import annotations

import unittest
from xml.etree import ElementTree

from svgraf import ChartSpec, render
from svgraf.theme import theme_names
from svgraf.templates import SAMPLES


class TestRender(unittest.TestCase):
    def test_every_type_produces_valid_xml(self) -> None:
        for chart_type, raw in SAMPLES.items():
            with self.subTest(chart_type=chart_type):
                svg = render(ChartSpec.from_dict(raw))
                root = ElementTree.fromstring(svg)
                self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
                self.assertIn("viewBox", root.attrib)

    def test_render_is_deterministic(self) -> None:
        for raw in SAMPLES.values():
            spec = ChartSpec.from_dict(raw)
            self.assertEqual(render(spec), render(spec))

    def test_every_theme_renders(self) -> None:
        raw = dict(SAMPLES["flowchart"])
        for theme in theme_names():
            with self.subTest(theme=theme):
                spec = ChartSpec.from_dict({**raw, "theme": theme})
                svg = render(spec)
                ElementTree.fromstring(svg)
                self.assertIn(theme, svg)

    def test_labels_are_xml_escaped(self) -> None:
        raw = {
            "type": "flowchart",
            "title": '<script>alert("x")</script>',
            "data": {
                "nodes": [
                    {"id": "a", "label": '<img src=x onerror="boom">' },
                    {"id": "b", "label": 'A & B'},
                ],
                "edges": [{"from": "a", "to": "b"}],
            },
        }
        svg = render(ChartSpec.from_dict(raw))
        self.assertNotIn("<script>", svg)
        self.assertNotIn("<img", svg)
        self.assertIn("&lt;script&gt;", svg)
        self.assertIn("&amp;", svg)
        ElementTree.fromstring(svg)

    def test_accessibility_metadata(self) -> None:
        svg = render(ChartSpec.from_dict(SAMPLES["pie"]))
        self.assertIn("<title", svg)
        self.assertIn("<desc", svg)
        self.assertIn('role="img"', svg)

    def test_invalid_spec_raises(self) -> None:
        spec = ChartSpec(type="pie", data={"items": [{"label": "x", "value": -5}]})
        with self.assertRaises(ValueError):
            render(spec)

    def test_unsupported_type_raises(self) -> None:
        spec = ChartSpec(type="telepathy", data={})
        with self.assertRaises(ValueError):
            render(spec)


if __name__ == "__main__":
    unittest.main()
