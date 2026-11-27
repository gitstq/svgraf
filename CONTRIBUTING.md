# 贡献指南

欢迎为 svgraf 贡献代码、文档或图表样例。本项目坚持**零依赖核心**、**确定性输出**与**全量自测**三条底线。

## 开发环境

```bash
git clone https://github.com/gitstq/svgraf.git
cd svgraf
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
```

核心功能只依赖 Python 3.8+ 标准库，不需要安装任何第三方包。

## 提交前检查

```bash
bash scripts/check.sh
```

该脚本会执行全部单元测试，并验证 CLI 的 `list` / `themes` 子命令可用。

## 编码约定

- 使用 4 空格缩进，遵循 PEP 8。
- 公共模块、类与函数均编写 docstring。
- 所有面向用户的文本使用简体中文或英文，避免机翻腔。
- 新增图表类型必须同时提供：`spec.py` 字段校验、`charts_*.py` 渲染器、`templates.py` 样例、对应单元测试。
- 渲染函数必须是纯函数：相同输入永远产生相同 SVG。

## 提交规范

采用 Angular 约定式提交：

```
feat: 新增雷达图渲染器
fix: 修复流程图中自环连线被裁剪的问题
docs: 补充繁体中文 README
refactor: 抽取通用坐标轴绘制逻辑
test: 增加 XML 转义安全测试
chore: 更新打包脚本
```

## 拉取请求

1. 从 `main` 创建功能分支。
2. 确保 `scripts/check.sh` 全部通过。
3. 在 PR 描述中说明动机、变更点与验证方式。
4. 不要提交生成产物（`dist/`、`build/`、`__pycache__/`）。

## 行为准则

尊重所有贡献者，拒绝任何形式的骚扰。发现安全问题请通过 Issue 私下反馈，勿公开披露细节。
