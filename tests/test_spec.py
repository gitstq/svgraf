"""Tests for specification parsing and validation."""

from __future__ import annotations

import unittest

from svgraf.spec import SUPPORTED_TYPES, ChartSpec
from svgraf.templates import SAMPLES


class TestChartSpec(unittest.TestCase):
    def test_every_sample_is_valid(self) -> None:
        for chart_type, raw in SAMPLES.items():
            with self.subTest(chart_type=chart_type):
                spec = ChartSpec.from_dict(raw)
                self.assertEqual(spec.validate(), [])

    def test_all_types_have_samples(self) -> None:
        self.assertEqual(set(SAMPLES), set(SUPPORTED_TYPES))

    def test_missing_type_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ChartSpec.from_dict({"title": "no type"})

    def test_non_object_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ChartSpec.from_dict([])  # type: ignore[arg-type]

    def test_non_object_data_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ChartSpec.from_dict({"type": "bar", "data": []})

    def test_unknown_type_and_theme(self) -> None:
        spec = ChartSpec(type="nope", theme="nope", data={})
        errors = spec.validate()
        self.assertTrue(any("Unknown chart type" in e for e in errors))
        self.assertTrue(any("Unknown theme" in e for e in errors))

    def test_size_bounds(self) -> None:
        spec = ChartSpec(type="bar", width=50, height=20000, data={})
        errors = spec.validate()
        size_errors = [e for e in errors if "'width'" in e or "'height'" in e]
        self.assertEqual(len(size_errors), 2)

    def test_flowchart_dangling_edge(self) -> None:
        spec = ChartSpec(
            type="flowchart",
            data={
                "nodes": [{"id": "a", "label": "A"}],
                "edges": [{"from": "a", "to": "ghost"}],
            },
        )
        self.assertTrue(any("unknown node" in e for e in spec.validate()))

    def test_tree_bad_parent(self) -> None:
        spec = ChartSpec(
            type="tree",
            data={"nodes": [{"id": "a", "label": "A", "parent": "ghost"}]},
        )
        self.assertTrue(any("unknown node" in e for e in spec.validate()))

    def test_bar_series_length_mismatch(self) -> None:
        spec = ChartSpec(
            type="bar",
            data={
                "categories": ["Q1", "Q2"],
                "series": [{"name": "s", "values": [1]}],
            },
        )
        self.assertTrue(any("categories" in e for e in spec.validate()))

    def test_pie_negative_value(self) -> None:
        spec = ChartSpec(type="pie", data={"items": [{"label": "x", "value": -1}]})
        self.assertTrue(any("non-negative" in e for e in spec.validate()))

    def test_heatmap_bad_matrix(self) -> None:
        spec = ChartSpec(
            type="heatmap",
            data={"rows": ["r"], "columns": ["c"], "values": [["bad"]]},
        )
        self.assertTrue(any("must be a number" in e for e in spec.validate()))

    def test_unknown_top_level_keys_are_ignored(self) -> None:
        raw = dict(SAMPLES["bar"])
        raw["future_field"] = "ignored"
        spec = ChartSpec.from_dict(raw)
        self.assertEqual(spec.validate(), [])

    def test_defaults(self) -> None:
        spec = ChartSpec.from_dict({"type": "kanban", "data": SAMPLES["kanban"]["data"]})
        self.assertEqual(spec.theme, "light")
        self.assertEqual((spec.width, spec.height), (1200, 800))


if __name__ == "__main__":
    unittest.main()
