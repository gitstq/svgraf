# svgraf

> 零依赖 · 离线优先 · 确定性输出的 SVG 图表生成引擎

[English](README.en.md) · [繁體中文](README.zh-TW.md) · [简体中文](README.md)

---

## 🎉 介绍

写图表这件事，一直有个让人别扭的取舍。

Mermaid 能 diff、能进 Git，但视觉天花板很低，发出去的图总带着一股模板味；各类 AI 绘图 Skill 能生成编辑级的漂亮图表，却依赖大模型、不可复现，今天生成的图和明天可能不一样，塞进 CI 里更是想都别想。

**svgraf** 想把这两件事合起来：用一份纯 JSON 描述图表，本地、离线、零第三方依赖地生成可直接发布的 SVG。同一份输入，在任何机器、任何时间都会得到逐字节一致的输出。

设计取向很明确：

- **不联网**：不调用任何 API，不加载外部字体或图片。
- **不装依赖**：核心只用 Python 3.8+ 标准库。
- **不靠运气**：布局是确定性的，输出可 diff、可锁定、可进 CI。
- **不将就好看**：内置 7 套编辑级主题，1px 细线、单一强调色、克制的信息密度。

适合写文档、做幻灯片、出社交卡片，也适合把图表生成接进自动化流水线。

## ✨ 特性

| 特性 | 说明 |
| --- | --- |
| 🧩 14 种图表 | 流程图、树图、组织架构、思维导图、时序图、状态机、时间线、甘特图、柱状图、折线图、饼图、四象限、热力图、看板 |
| 🎨 7 套主题 | light / dark / blueprint / mono / pastel / neon / solarized |
| 📤 三种导出 | SVG 矢量、自包含响应式 HTML、PNG（可选额外依赖） |
| 🪶 零依赖核心 | 只用标准库，装得上、跑得动、审计得清 |
| 🔁 确定性输出 | 同输入同输出，可复现、可 diff、适合 CI 门禁 |
| 🛡️ 安全转义 | 所有标签与文本经过 XML 转义，用户输入无法注入标记 |
| ✅ 前置校验 | 字段、引用、数值、尺寸统一校验，报错定位到具体路径 |
| 🧪 全量自测 | 31 个单元测试覆盖渲染、校验、CLI 与导出 |
| 📦 开箱样例 | 14 份可直接运行的 JSON 规格，一条命令出图 |
| 🔌 双入口 | CLI 与 Python API 均可使用 |

## 🚀 快速开始

### 安装

```bash
pip install svgraf
```

或从源码安装：

```bash
git clone https://github.com/gitstq/svgraf.git
cd svgraf
pip install -e .
```

核心功能不需要任何第三方包。只有导出 PNG 时才需要：

```bash
pip install 'svgraf[png]'
```

### 3 分钟上手

```bash
# 1. 拿一份样例
svgraf init flowchart -o demo.json

# 2. 先校验一下
svgraf lint demo.json

# 3. 渲染成 SVG
svgraf render demo.json -o demo.svg

# 4. 换深色主题，导出自包含 HTML
svgraf render demo.json -o demo.html --theme dark
```

双击 `demo.html` 就能在浏览器里看到图表——不需要构建步骤，也不需要联网。

## 📖 使用指南

### CLI 命令

| 命令 | 用途 |
| --- | --- |
| `svgraf render SPEC -o OUT` | 渲染图表，按扩展名决定 SVG / HTML / PNG |
| `svgraf render SPEC --format html` | 显式指定导出格式 |
| `svgraf lint SPEC` | 只校验不渲染，问题定位到字段路径 |
| `svgraf list` | 列出全部图表类型 |
| `svgraf themes` | 列出全部主题 |
| `svgraf init TYPE -o OUT` | 生成该类型的样例规格 |
| `svgraf -V` | 查看版本 |

`SPEC` 可以是文件路径，也可以是 `-`（从标准输入读取 JSON）。

用覆写参数可以在不改文件的情况下试主题：

```bash
svgraf render examples/pie.json --theme neon --title "流量构成" -o preview.svg
```

### Python API

```python
from svgraf import ChartSpec, render, export

spec = ChartSpec.from_dict({
    "type": "flowchart",
    "title": "发布流水线",
    "theme": "blueprint",
    "data": {
        "nodes": [
            {"id": "a", "label": "提交代码", "shape": "round"},
            {"id": "b", "label": "自动构建"},
            {"id": "c", "label": "部署生产", "shape": "round", "highlight": True},
        ],
        "edges": [
            {"from": "a", "to": "b"},
            {"from": "b", "to": "c", "label": "通过"},
        ],
    },
})

svg = render(spec)          # 返回完整 SVG 字符串
export(spec, "chart.html")  # 直接写文件
```

`render()` 会先校验规格，遇到问题抛出带具体路径的 `ValueError`。完整可运行示例见 [`examples/integration.py`](examples/integration.py)，它会批量校验、渲染并导出全部 14 种图表。

### 规格结构

所有图表共用一组顶层字段：

| 字段 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `type` | string | 必填 | 图表类型，见 `svgraf list` |
| `title` | string | `""` | 标题，写入 SVG `<title>` |
| `theme` | string | `light` | 主题名 |
| `width` / `height` | int | `1200` / `800` | 画布尺寸，100–10000 |
| `data` | object | `{}` | 图表专属数据 |

`data` 的字段随类型变化，直接参考 `examples/` 下的 14 份样例即可。几个常用结构：

- **flowchart**：`nodes`（`id` / `label` / `shape` / `highlight`）+ `edges`（`from` / `to` / `label`）
- **tree / org / mindmap**：`nodes`，用 `parent` 指向父节点 id
- **sequence**：`actors` + `messages`（`from` / `to` / `label`）
- **bar / line**：`categories` + `series`（`name` / `values`）
- **heatmap**：`rows` + `columns` + 二维 `values`

## 💡 设计迭代

### 为什么另起炉灶

| 维度 | Mermaid | AI 绘图 Skill | svgraf |
| --- | --- | --- | --- |
| 输出质量 | 模板化 | 编辑级 | 编辑级、主题统一 |
| 可复现 | 是 | 否（依赖模型） | 是（纯函数） |
| 离线可用 | 是 | 部分 | 是 |
| 第三方依赖 | 运行时 JS | 大模型 / MCP | 无 |
| CI 集成 | 一般 | 困难 | 原生 |
| 学习成本 | 新 DSL | 自然语言 | JSON + 一条命令 |

### 关键设计决策

1. **纯函数渲染**：渲染器不读文件、不取时间、不访问网络，输出只由规格决定。
2. **安全优先**：所有用户输入经 XML 转义，标签文本无法注入 `<script>`。
3. **前置校验**：引用完整性、数值类型、数组长度在进入渲染器之前检查完毕。
4. **模块分层**：`spec` / `theme` / `layout` / `draw` / `charts_*` / `render` / `cli` 各司其职，新增图表类型只需补三处。
5. **可复现布局**：分层拓扑、树形递归、径向环布局全部自研，不引入布局引擎。

### 路线图

- [x] v1.0.0：14 种图表、7 套主题、三格式导出、CLI + API
- [ ] 甘特图里程碑标记与依赖箭头
- [ ] 主题自定义文件（JSON 调色板）
- [ ] SVG → PNG 内置光栅化（去除可选依赖）
- [ ] 图表规格 Schema 与编辑器补全

## 📦 打包部署

### 本地构建

```bash
bash scripts/build.sh
```

脚本生成 `dist/` 下的 sdist 与 wheel；若环境装有 PyInstaller，还会额外产出独立二进制。

### 完整校验

```bash
bash scripts/check.sh
```

跑完全部 31 个单元测试，并检查 CLI 可用性。

### 在 CI 中使用

```yaml
- run: pip install svgraf
- run: svgraf lint examples/flowchart.json
- run: svgraf render examples/flowchart.json -o docs/chart.svg
```

因为输出是确定性的，可以把生成的 SVG 提交进仓库，用 diff 审查图表变化。

### Docker（可选）

```dockerfile
FROM python:3.11-slim
RUN pip install svgraf
ENTRYPOINT ["svgraf"]
```

## 🤝 贡献

欢迎提交代码、文档与图表样例，详见 [CONTRIBUTING.md](CONTRIBUTING.md)。提交信息遵循 Angular 约定：`feat:` / `fix:` / `docs:` / `refactor:` / `test:` / `chore:`。

## 📄 协议

本项目基于 [MIT License](LICENSE) 发布，可自由用于商业与私人项目。
