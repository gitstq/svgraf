"""Tests for the command line interface."""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from svgraf.cli import main


def invoke(*argv: str) -> tuple:
    """Run the CLI in-process and capture its streams."""
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        code = main(list(argv))
    return code, stdout.getvalue(), stderr.getvalue()


class TestCLI(unittest.TestCase):
    def test_list_and_themes(self) -> None:
        code, out, err = invoke("list")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("flowchart", out)
        self.assertIn("kanban", out)
        code, out, err = invoke("themes")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("blueprint", out)

    def test_lint_valid_and_invalid(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            good = Path(directory) / "good.json"
            good.write_text(json.dumps({
                "type": "flowchart",
                "data": {
                    "nodes": [{"id": "a", "label": "A"}],
                    "edges": [],
                },
            }), encoding="utf-8")
            code, out, err = invoke("lint", str(good))
            self.assertEqual(code, 0)
            self.assertIn("ok:", out)

            bad = Path(directory) / "bad.json"
            bad.write_text(json.dumps({"type": "bar", "data": {}}), encoding="utf-8")
            code, out, err = invoke("lint", str(bad))
            self.assertEqual(code, 1)
            self.assertIn("error:", err)

    def test_render_to_stdout_and_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            spec = Path(directory) / "spec.json"
            spec.write_text(json.dumps({
                "type": "pie",
                "title": "Share",
                "data": {"items": [{"label": "a", "value": 1}]},
            }), encoding="utf-8")

            code, out, err = invoke("render", str(spec))
            self.assertEqual((code, err), (0, ""))
            self.assertIn("<svg", out)

            target = Path(directory) / "out.svg"
            code, out, err = invoke("render", str(spec), "-o", str(target))
            self.assertEqual((code, err), (0, ""))
            self.assertIn("wrote", out)
            self.assertIn("<svg", target.read_text(encoding="utf-8"))

    def test_init_and_force(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "sample.json"
            code, out, err = invoke("init", "gantt", "-o", str(target))
            self.assertEqual((code, err), (0, ""))
            payload = json.loads(target.read_text(encoding="utf-8"))
            self.assertEqual(payload["type"], "gantt")

            code, out, err = invoke("init", "gantt", "-o", str(target))
            self.assertEqual(code, 1)
            self.assertIn("already exists", err)

            code, out, err = invoke("init", "gantt", "-o", str(target), "--force")
            self.assertEqual((code, err), (0, ""))

    def test_missing_file(self) -> None:
        code, out, err = invoke("lint", "/nonexistent/spec.json")
        self.assertEqual(code, 1)
        self.assertIn("not found", err)


if __name__ == "__main__":
    unittest.main()
