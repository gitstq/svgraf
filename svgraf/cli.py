"""Command line interface for svgraf."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import __version__
from .render import export, render, render_json, to_html
from .spec import SUPPORTED_TYPES, ChartSpec
from .templates import sample_spec
from .theme import theme_names


def _load_raw(path: str) -> Dict[str, Any]:
    """Read a JSON specification from a path or from standard input."""
    if path == "-":
        raw = json.load(sys.stdin)
    else:
        source = Path(path)
        if not source.is_file():
            raise FileNotFoundError(f"Specification not found: {path}")
        raw = json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Specification must be a JSON object")
    return raw


def build_parser() -> argparse.ArgumentParser:
    """Construct the top-level argument parser."""
    parser = argparse.ArgumentParser(
        prog="svgraf",
        description="Zero-dependency, deterministic SVG chart generation engine.",
    )
    parser.add_argument(
        "-V", "--version", action="version", version=f"svgraf {__version__}"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    render_cmd = sub.add_parser("render", help="Render a JSON spec to SVG/HTML/PNG")
    render_cmd.add_argument("spec", help="Path to JSON spec, or '-' for stdin")
    render_cmd.add_argument("-o", "--output", help="Output path (default: stdout)")
    render_cmd.add_argument("--format", dest="fmt", choices=["svg", "html", "png"])
    render_cmd.add_argument("--theme", help="Override the theme in the spec")
    render_cmd.add_argument("--title", help="Override the chart title")
    render_cmd.add_argument("--width", type=int, help="Override canvas width")
    render_cmd.add_argument("--height", type=int, help="Override canvas height")

    lint_cmd = sub.add_parser("lint", help="Validate a specification without rendering")
    lint_cmd.add_argument("spec", help="Path to JSON spec, or '-' for stdin")

    sub.add_parser("list", help="List all supported chart types")
    sub.add_parser("themes", help="List all built-in themes")

    init_cmd = sub.add_parser("init", help="Write a sample specification for a chart type")
    init_cmd.add_argument("chart_type", choices=SUPPORTED_TYPES)
    init_cmd.add_argument("-o", "--output", help="Output path (default: <type>.json)")
    init_cmd.add_argument("--force", action="store_true", help="Overwrite existing file")

    return parser


def _apply_overrides(spec: ChartSpec, args: argparse.Namespace) -> ChartSpec:
    """Apply command-line overrides on top of a parsed specification."""
    if args.theme:
        spec.theme = args.theme
    if args.title:
        spec.title = args.title
    if args.width:
        spec.width = args.width
    if args.height:
        spec.height = args.height
    return spec


def main(argv: Optional[List[str]] = None) -> int:
    """Entry point returning a process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "render":
            spec = _apply_overrides(ChartSpec.from_dict(_load_raw(args.spec)), args)
            if args.output:
                target = export(spec, args.output, args.fmt)
                print(f"wrote {target}")
            else:
                svg = render(spec)
                if (args.fmt or "svg").lower() in ("html", "htm"):
                    sys.stdout.write(to_html(svg, spec.title or "svgraf chart"))
                else:
                    sys.stdout.write(svg)
            return 0

        if args.command == "lint":
            spec = ChartSpec.from_dict(_load_raw(args.spec))
            errors = spec.validate()
            if errors:
                for error in errors:
                    print(f"error: {error}", file=sys.stderr)
                return 1
            print(f"ok: {spec.type} / {spec.theme} / {spec.width}x{spec.height}")
            return 0

        if args.command == "list":
            for chart_type in SUPPORTED_TYPES:
                print(chart_type)
            return 0

        if args.command == "themes":
            for theme in theme_names():
                print(theme)
            return 0

        if args.command == "init":
            target = Path(args.output or f"{args.chart_type}.json")
            if target.exists() and not args.force:
                raise FileExistsError(f"{target} already exists (use --force to overwrite)")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(
                json.dumps(sample_spec(args.chart_type), ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            print(f"wrote {target}")
            return 0

    except (ValueError, KeyError, OSError, FileExistsError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    parser.print_help()
    return 2
