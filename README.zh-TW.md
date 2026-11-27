# svgraf

> 零依賴 · 離線優先 · 輸出可重現的 SVG 圖表產生器

[English](README.en.md) · [繁體中文](README.zh-TW.md) · [简体中文](README.md)

---

## 🎉 介紹

畫圖表這件事，一直有個令人彆扭的取捨。

Mermaid 好維護、能進 Git，但視覺天花板很低，產出的圖總帶著一股模板感；各家 AI 繪圖 Skill 能做出編輯級的漂亮圖表，卻得仰賴模型、無法重現，今天跟明天出的圖可能不一樣，放進 CI 更是想都別想。

**svgraf** 想把兩邊的好處合在一起：用一份純 JSON 描述圖表，在本機、離線、不裝任何第三方套件的情況下，產生可以直接發表的 SVG。同一份輸入，在任何機器、任何時間都會得到逐位元組一致的結果。

設計取向很明確：

- **不連網**：不呼叫任何 API，不載入外部字型或圖片。
- **不裝依賴**：核心只用 Python 3.8+ 標準函式庫。
- **不靠運氣**：版面配置是確定性的，輸出可 diff、可鎖定、可進 CI。
- **不將就美感**：內建 7 套編輯級主題，1px 細線、單一強調色、克制的資訊密度。

適合寫文件、做簡報、出社群卡片，也適合把圖表產生接進自動化流程。

## ✨ 特性

| 特性 | 說明 |
| --- | --- |
| 🧩 14 種圖表 | 流程圖、樹狀圖、組織架構、心智圖、時序圖、狀態機、時間軸、甘特圖、長條圖、折線圖、圓餅圖、四象限、熱圖、看板 |
| 🎨 7 套主題 | light / dark / blueprint / mono / pastel / neon / solarized |
| 📤 三種輸出 | 向量 SVG、自包含響應式 HTML、PNG（需額外安裝） |
| 🪶 零依賴核心 | 只用標準函式庫，裝得上、跑得動、稽核得清楚 |
| 🔁 確定性輸出 | 相同輸入得到相同結果，可重現、可 diff、適合 CI 把關 |
| 🛡️ 安全跳脫 | 所有標籤與文字都經過 XML 跳脫，使用者輸入無法注入標記 |
| ✅ 事前驗證 | 欄位、參照、數值、尺寸統一檢查，錯誤直接指向確切路徑 |
| 🧪 完整測試 | 31 個單元測試涵蓋渲染、驗證、CLI 與輸出 |
| 📦 現成範例 | 14 份可直接執行的 JSON 規格，一個指令就出圖 |
| 🔌 雙入口 | CLI 與 Python API 都能用 |

## 🚀 快速開始

### 安裝

```bash
pip install svgraf
```

或從原始碼安裝：

```bash
git clone https://github.com/gitstq/svgraf.git
cd svgraf
pip install -e .
```

核心功能不需要任何第三方套件，只有輸出 PNG 時才需要：

```bash
pip install 'svgraf[png]'
```

### 三分鐘上手

```bash
# 1. 拿一份範例
svgraf init flowchart -o demo.json

# 2. 先檢查一下
svgraf lint demo.json

# 3. 渲染成 SVG
svgraf render demo.json -o demo.svg

# 4. 換深色主題，輸出自包含 HTML
svgraf render demo.json -o demo.html --theme dark
```

雙擊 `demo.html` 就能在瀏覽器裡看到圖表——不需要建置步驟，也不需要連網。

## 📖 使用指南

### CLI 指令

| 指令 | 用途 |
| --- | --- |
| `svgraf render SPEC -o OUT` | 渲染圖表，依副檔名決定 SVG / HTML / PNG |
| `svgraf render SPEC --format html` | 明確指定輸出格式 |
| `svgraf lint SPEC` | 只驗證不渲染，問題會指向欄位路徑 |
| `svgraf list` | 列出所有圖表類型 |
| `svgraf themes` | 列出所有主題 |
| `svgraf init TYPE -o OUT` | 產生該類型的範例規格 |
| `svgraf -V` | 查看版本 |

`SPEC` 可以是檔案路徑，也可以是 `-`（從標準輸入讀取 JSON）。

用覆寫參數可以在不改檔案的情況下試主題：

```bash
svgraf render examples/pie.json --theme neon --title "流量來源" -o preview.svg
```

### Python API

```python
from svgraf import ChartSpec, render, export

spec = ChartSpec.from_dict({
    "type": "flowchart",
    "title": "發布流程",
    "theme": "blueprint",
    "data": {
        "nodes": [
            {"id": "a", "label": "提交程式碼", "shape": "round"},
            {"id": "b", "label": "自動建置"},
            {"id": "c", "label": "部署上線", "shape": "round", "highlight": True},
        ],
        "edges": [
            {"from": "a", "to": "b"},
            {"from": "b", "to": "c", "label": "通過"},
        ],
    },
})

svg = render(spec)          # 回傳完整 SVG 字串
export(spec, "chart.html")  # 直接寫檔
```

`render()` 會先驗證規格，遇到問題會擲出附帶確切路徑的 `ValueError`。完整可執行範例見 [`examples/integration.py`](examples/integration.py)，它會批次驗證、渲染並輸出全部 14 種圖表。

### 規格結構

所有圖表共用一組頂層欄位：

| 欄位 | 型別 | 預設值 | 說明 |
| --- | --- | --- | --- |
| `type` | string | 必填 | 圖表類型，見 `svgraf list` |
| `title` | string | `""` | 標題，寫入 SVG `<title>` |
| `theme` | string | `light` | 主題名稱 |
| `width` / `height` | int | `1200` / `800` | 畫布尺寸，100–10000 |
| `data` | object | `{}` | 圖表專屬資料 |

`data` 的欄位隨類型而異，直接參考 `examples/` 底下的 14 份範例最快。幾個常用結構：

- **flowchart**：`nodes`（`id` / `label` / `shape` / `highlight`）+ `edges`（`from` / `to` / `label`）
- **tree / org / mindmap**：`nodes`，用 `parent` 指向父節點 id
- **sequence**：`actors` + `messages`（`from` / `to` / `label`）
- **bar / line**：`categories` + `series`（`name` / `values`）
- **heatmap**：`rows` + `columns` + 二維 `values`

## 💡 設計迭代

### 為什麼另起爐灶

| 面向 | Mermaid | AI 繪圖 Skill | svgraf |
| --- | --- | --- | --- |
| 輸出品質 | 模板化 | 編輯級 | 編輯級、主題一致 |
| 可重現 | 是 | 否（仰賴模型） | 是（純函式） |
| 離線可用 | 是 | 部分 | 是 |
| 第三方依賴 | 執行期 JS | 大模型 / MCP | 無 |
| CI 整合 | 普通 | 困難 | 原生 |
| 學習成本 | 新 DSL | 自然語言 | JSON + 一個指令 |

### 關鍵設計決策

1. **純函式渲染**：渲染器不讀檔、不取時間、不連網路，輸出只由規格決定。
2. **安全優先**：所有使用者輸入都經過 XML 跳脫，標籤文字無法注入 `<script>`。
3. **事前驗證**：參照完整性、數值型別、陣列長度都在進入渲染器前檢查完畢。
4. **模組分層**：`spec` / `theme` / `layout` / `draw` / `charts_*` / `render` / `cli` 各司其職，新增圖表類型只需改三處。
5. **可重現配置**：分層拓撲、樹狀遞迴、徑向環狀配置全部自研，不引入版面引擎。

### 路線圖

- [x] v1.0.0：14 種圖表、7 套主題、三種輸出格式、CLI + API
- [ ] 甘特圖里程碑標記與依賴箭頭
- [ ] 自訂主題檔（JSON 調色盤）
- [ ] 內建 SVG → PNG 點陣化（移除額外依賴）
- [ ] 規格 Schema 與編輯器自動完成

## 📦 打包部署

### 本機建置

```bash
bash scripts/build.sh
```

腳本會在 `dist/` 產生 sdist 與 wheel；若環境裝有 PyInstaller，還會額外產出獨立執行檔。

### 完整驗證

```bash
bash scripts/check.sh
```

執行全部 31 個單元測試，並檢查 CLI 是否可用。

### 在 CI 中使用

```yaml
- run: pip install svgraf
- run: svgraf lint examples/flowchart.json
- run: svgraf render examples/flowchart.json -o docs/chart.svg
```

因為輸出是確定性的，可以把產生的 SVG 提交進倉庫，用 diff 審查圖表變化。

### Docker（選用）

```dockerfile
FROM python:3.11-slim
RUN pip install svgraf
ENTRYPOINT ["svgraf"]
```

## 🤝 貢獻

歡迎提交程式碼、文件與圖表範例，詳見 [CONTRIBUTING.md](CONTRIBUTING.md)。提交訊息遵循 Angular 慣例：`feat:` / `fix:` / `docs:` / `refactor:` / `test:` / `chore:`。

## 📄 授權

本專案以 [MIT License](LICENSE) 發布，可自由用於商業與私人專案。
