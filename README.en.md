# svgraf

> Zero dependencies. Offline by default. Deterministic SVG charts.

[English](README.en.md) · [繁體中文](README.zh-TW.md) · [简体中文](README.md)

---

## 🎉 Introduction

Diagrams force an awkward trade-off.

Mermaid diffs beautifully and lives in Git, but its visual ceiling is low — the output always looks a little templated. AI drawing skills can produce editorial-grade graphics, yet they depend on a model, are not reproducible, and are all but unusable in CI.

**svgraf** brings the two together. Describe a chart in plain JSON, then render it locally, offline, with no third-party packages. The same input produces byte-for-byte identical output on any machine, at any time.

The design is deliberately opinionated:

- **No network calls**: no API requests, no external fonts, no remote images.
- **No dependencies**: the Python 3.8+ standard library is all you need.
- **No luck**: deterministic layouts mean output you can diff, pin, and trust in CI.
- **No compromise on looks**: seven editorial themes, hairline strokes, one accent colour, restrained density.

It is a good fit for documentation, slides and social cards — and just as good inside an automated pipeline.

## ✨ Features

| Feature | Details |
| --- | --- |
| 🧩 14 chart types | Flowchart, tree, org chart, mind map, sequence, state machine, timeline, Gantt, bar, line, pie, quadrant, heatmap, Kanban |
| 🎨 7 themes | light / dark / blueprint / mono / pastel / neon / solarized |
| 📤 3 export formats | Vector SVG, self-contained responsive HTML, PNG (optional extra) |
| 🪶 Dependency-free core | Standard library only — easy to install, run and audit |
| 🔁 Deterministic output | Same input, same bytes; reproducible, diffable, CI-ready |
| 🛡️ Safe by default | Every label and text node is XML-escaped; user input cannot inject markup |
| ✅ Upfront validation | Fields, references, numbers and dimensions are checked with precise paths |
| 🧪 Fully tested | 31 unit tests covering rendering, validation, CLI and exports |
| 📦 Ready-made samples | 14 runnable JSON specs — one command to a chart |
| 🔌 Two entry points | Use the CLI or import the Python API |

## 🚀 Quick start

### Installation

```bash
pip install svgraf
```

Or from source:

```bash
git clone https://github.com/gitstq/svgraf.git
cd svgraf
pip install -e .
```

The core needs no third-party packages. PNG export is the only feature with an extra:

```bash
pip install 'svgraf[png]'
```

### Up and running in 3 minutes

```bash
# 1. Grab a sample spec
svgraf init flowchart -o demo.json

# 2. Validate it first
svgraf lint demo.json

# 3. Render to SVG
svgraf render demo.json -o demo.svg

# 4. Try a dark theme and export self-contained HTML
svgraf render demo.json -o demo.html --theme dark
```

Double-click `demo.html` to view the chart in a browser — no build step, no network access.

## 📖 Usage guide

### CLI commands

| Command | Purpose |
| --- | --- |
| `svgraf render SPEC -o OUT` | Render a chart; the extension picks SVG / HTML / PNG |
| `svgraf render SPEC --format html` | Choose the export format explicitly |
| `svgraf lint SPEC` | Validate without rendering; errors point to a field path |
| `svgraf list` | List every supported chart type |
| `svgraf themes` | List every built-in theme |
| `svgraf init TYPE -o OUT` | Write a sample spec for a chart type |
| `svgraf -V` | Print the version |

`SPEC` may be a file path or `-` to read JSON from standard input.

Override flags let you try a theme without touching the file:

```bash
svgraf render examples/pie.json --theme neon --title "Traffic sources" -o preview.svg
```

### Python API

```python
from svgraf import ChartSpec, render, export

spec = ChartSpec.from_dict({
    "type": "flowchart",
    "title": "Release pipeline",
    "theme": "blueprint",
    "data": {
        "nodes": [
            {"id": "a", "label": "Commit", "shape": "round"},
            {"id": "b", "label": "Build"},
            {"id": "c", "label": "Deploy", "shape": "round", "highlight": True},
        ],
        "edges": [
            {"from": "a", "to": "b"},
            {"from": "b", "to": "c", "label": "pass"},
        ],
    },
})

svg = render(spec)          # a complete SVG document as a string
export(spec, "chart.html")  # write a file directly
```

`render()` validates the spec first and raises a `ValueError` with the exact path on failure. A complete runnable example lives in [`examples/integration.py`](examples/integration.py) — it validates, renders and exports all 14 chart types in one pass.

### Spec structure

All chart types share the same top-level fields:

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `type` | string | required | Chart type; see `svgraf list` |
| `title` | string | `""` | Title written into SVG `<title>` |
| `theme` | string | `light` | Theme name |
| `width` / `height` | int | `1200` / `800` | Canvas size, 100–10000 |
| `data` | object | `{}` | Chart-specific data |

The shape of `data` varies by type; the 14 files under `examples/` are the fastest reference. Common shapes:

- **flowchart**: `nodes` (`id` / `label` / `shape` / `highlight`) plus `edges` (`from` / `to` / `label`)
- **tree / org / mindmap**: `nodes`, with `parent` pointing at a parent node id
- **sequence**: `actors` plus `messages` (`from` / `to` / `label`)
- **bar / line**: `categories` plus `series` (`name` / `values`)
- **heatmap**: `rows` plus `columns` plus a 2D `values` matrix

## 💡 Design & iteration

### Why a fresh approach

| Dimension | Mermaid | AI drawing skill | svgraf |
| --- | --- | --- | --- |
| Visual quality | Templated | Editorial | Editorial, consistent themes |
| Reproducible | Yes | No (model-dependent) | Yes (pure functions) |
| Works offline | Yes | Partial | Yes |
| Third-party deps | Runtime JS | LLM / MCP | None |
| CI integration | Awkward | Difficult | Native |
| Learning curve | New DSL | Natural language | JSON + one command |

### Key design decisions

1. **Pure rendering**: renderers never read files, read the clock, or touch the network; output depends solely on the spec.
2. **Safety first**: all user input is XML-escaped, so a label cannot inject `<script>`.
3. **Validate early**: reference integrity, value types and array lengths are checked before any renderer runs.
4. **Layered modules**: `spec` / `theme` / `layout` / `draw` / `charts_*` / `render` / `cli` each own one concern; adding a type touches three places.
5. **Reproducible layouts**: layered topological, recursive tree and radial ring layouts are hand-written — no layout engine.

### Roadmap

- [x] v1.0.0: 14 chart types, 7 themes, 3 export formats, CLI + API
- [ ] Gantt milestone markers and dependency arrows
- [ ] Custom theme files (JSON palettes)
- [ ] Built-in SVG → PNG rasterisation (drop the optional extra)
- [ ] JSON Schema for specs and editor completion

## 📦 Packaging & deployment

### Build locally

```bash
bash scripts/build.sh
```

The script writes an sdist and a wheel to `dist/`; if PyInstaller is available it also produces a standalone binary.

### Full verification

```bash
bash scripts/check.sh
```

Runs all 31 unit tests and smoke-checks the CLI.

### Use it in CI

```yaml
- run: pip install svgraf
- run: svgraf lint examples/flowchart.json
- run: svgraf render examples/flowchart.json -o docs/chart.svg
```

Output is deterministic, so you can commit generated SVGs and review chart changes through diffs.

### Docker (optional)

```dockerfile
FROM python:3.11-slim
RUN pip install svgraf
ENTRYPOINT ["svgraf"]
```

## 🤝 Contributing

Code, docs and new chart samples are all welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). Commit messages follow the Angular convention: `feat:` / `fix:` / `docs:` / `refactor:` / `test:` / `chore:`.

## 📄 License

Released under the [MIT License](LICENSE). Free for commercial and private use.
