#!/usr/bin/env python3
"""End-to-end integration example for svgraf.

Usage::

    python3 examples/integration.py [output_directory]

The script validates every bundled sample, renders it to SVG and exports a
self-contained HTML page. It demonstrates the intended batch/CI workflow.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Allow running this file directly from a source checkout without installing.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from svgraf import ChartSpec, export, render, theme_names
from svgraf.templates import SAMPLES


def main() -> int:
    output = Path(sys.argv[1] if len(sys.argv) > 1 else "svgraf-output")
    output.mkdir(parents=True, exist_ok=True)

    rendered = 0
    for name, raw in SAMPLES.items():
        spec = ChartSpec.from_dict(raw)
        errors = spec.validate()
        if errors:
            print(f"skip {name}: {errors[0]}")
            continue
        svg = render(spec)
        (output / f"{name}.svg").write_text(svg, encoding="utf-8")
        export(spec, output / f"{name}.html")
        rendered += 1
        print(f"rendered {name}: {len(svg)} bytes")

    print(f"themes: {', '.join(theme_names())}")
    print(f"output: {output.resolve()}")
    print(f"total: {rendered}/{len(SAMPLES)} charts")
    return 0 if rendered == len(SAMPLES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
