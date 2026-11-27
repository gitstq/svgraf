"""Ready-to-use specification templates for every chart type."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict

from .spec import SUPPORTED_TYPES

__all__ = ["sample_spec", "SAMPLES"]


SAMPLES: Dict[str, Dict[str, Any]] = {
    "flowchart": {
        "type": "flowchart",
        "title": "发布流水线",
        "theme": "light",
        "width": 1200,
        "height": 720,
        "data": {
            "nodes": [
                {"id": "a", "label": "提交代码", "shape": "round"},
                {"id": "b", "label": "自动构建", "shape": "rect"},
                {"id": "c", "label": "单元测试", "shape": "diamond"},
                {"id": "d", "label": "部署生产", "shape": "round", "highlight": True},
            ],
            "edges": [
                {"from": "a", "to": "b"},
                {"from": "b", "to": "c"},
                {"from": "c", "to": "d", "label": "通过"},
            ],
        },
    },
    "tree": {
        "type": "tree",
        "title": "产品模块树",
        "theme": "blueprint",
        "width": 1200,
        "height": 760,
        "data": {
            "nodes": [
                {"id": "root", "label": "产品"},
                {"id": "web", "label": "Web 端", "parent": "root"},
                {"id": "mobile", "label": "移动端", "parent": "root"},
                {"id": "ui", "label": "设计系统", "parent": "web"},
                {"id": "api", "label": "API 服务", "parent": "web"},
                {"id": "ios", "label": "iOS", "parent": "mobile"},
                {"id": "android", "label": "Android", "parent": "mobile"},
            ]
        },
    },
    "org": {
        "type": "org",
        "title": "组织架构",
        "theme": "pastel",
        "width": 1200,
        "height": 760,
        "data": {
            "nodes": [
                {"id": "ceo", "label": "CEO"},
                {"id": "cto", "label": "CTO", "parent": "ceo"},
                {"id": "cfo", "label": "CFO", "parent": "ceo"},
                {"id": "eng", "label": "工程部", "parent": "cto"},
                {"id": "qa", "label": "质量部", "parent": "cto"},
                {"id": "fin", "label": "财务部", "parent": "cfo"},
            ]
        },
    },
    "mindmap": {
        "type": "mindmap",
        "title": "知识地图",
        "theme": "neon",
        "width": 1200,
        "height": 820,
        "data": {
            "nodes": [
                {"id": "core", "label": "学习"},
                {"id": "read", "label": "阅读", "parent": "core"},
                {"id": "practice", "label": "实践", "parent": "core"},
                {"id": "share", "label": "分享", "parent": "core"},
                {"id": "note", "label": "笔记", "parent": "read"},
                {"id": "project", "label": "项目", "parent": "practice"},
                {"id": "blog", "label": "博客", "parent": "share"},
            ]
        },
    },
    "sequence": {
        "type": "sequence",
        "title": "登录时序",
        "theme": "light",
        "width": 1200,
        "height": 720,
        "data": {
            "actors": [
                {"id": "user", "label": "用户"},
                {"id": "web", "label": "前端"},
                {"id": "api", "label": "网关"},
                {"id": "db", "label": "数据库"},
            ],
            "messages": [
                {"from": "user", "to": "web", "label": "输入凭据"},
                {"from": "web", "to": "api", "label": "POST /login"},
                {"from": "api", "to": "db", "label": "查询用户"},
                {"from": "db", "to": "api", "label": "返回记录"},
                {"from": "api", "to": "web", "label": "JWT Token"},
            ],
        },
    },
    "state": {
        "type": "state",
        "title": "订单状态机",
        "theme": "solarized",
        "width": 1200,
        "height": 720,
        "data": {
            "states": [
                {"id": "draft", "label": "草稿", "initial": True},
                {"id": "paid", "label": "已支付"},
                {"id": "shipped", "label": "已发货"},
                {"id": "done", "label": "已完成", "final": True},
                {"id": "cancelled", "label": "已取消"},
            ],
            "transitions": [
                {"from": "draft", "to": "paid", "label": "支付"},
                {"from": "paid", "to": "shipped", "label": "发货"},
                {"from": "shipped", "to": "done", "label": "签收"},
                {"from": "draft", "to": "cancelled", "label": "取消"},
            ],
        },
    },
    "timeline": {
        "type": "timeline",
        "title": "项目里程碑",
        "theme": "dark",
        "width": 1200,
        "height": 720,
        "data": {
            "events": [
                {"label": "立项", "date": "2026-01-05", "description": "确定范围与目标"},
                {"label": "原型", "date": "2026-02-12", "description": "完成交互原型"},
                {"label": "开发", "date": "2026-04-01", "description": "核心功能实现"},
                {"label": "测试", "date": "2026-06-18", "description": "全量回归验证"},
                {"label": "发布", "date": "2026-08-20", "description": "v1.0 正式上线"},
            ]
        },
    },
    "gantt": {
        "type": "gantt",
        "title": "迭代排期",
        "theme": "light",
        "width": 1200,
        "height": 720,
        "data": {
            "tasks": [
                {"name": "需求评审", "start": "2026-03-01", "end": "2026-03-08"},
                {"name": "架构设计", "start": "2026-03-09", "end": "2026-03-20"},
                {"name": "核心开发", "start": "2026-03-21", "end": "2026-04-25"},
                {"name": "集成测试", "start": "2026-04-26", "end": "2026-05-10"},
                {"name": "灰度发布", "start": "2026-05-11", "end": "2026-05-18"},
            ]
        },
    },
    "bar": {
        "type": "bar",
        "title": "季度营收对比",
        "theme": "light",
        "width": 1200,
        "height": 720,
        "data": {
            "categories": ["Q1", "Q2", "Q3", "Q4"],
            "series": [
                {"name": "2025", "values": [120, 156, 180, 210]},
                {"name": "2026", "values": [145, 190, 225, 268]},
            ],
        },
    },
    "line": {
        "type": "line",
        "title": "月度活跃用户",
        "theme": "dark",
        "width": 1200,
        "height": 720,
        "data": {
            "categories": ["1月", "2月", "3月", "4月", "5月", "6月"],
            "series": [
                {"name": "新用户", "values": [320, 410, 380, 520, 610, 700]},
                {"name": "回访用户", "values": [210, 250, 290, 310, 340, 420]},
            ],
        },
    },
    "pie": {
        "type": "pie",
        "title": "流量来源",
        "theme": "pastel",
        "width": 1200,
        "height": 720,
        "data": {
            "items": [
                {"label": "自然搜索", "value": 42},
                {"label": "直接访问", "value": 28},
                {"label": "社交媒体", "value": 18},
                {"label": "外部引荐", "value": 12},
            ]
        },
    },
    "quadrant": {
        "type": "quadrant",
        "title": "功能优先级",
        "theme": "light",
        "width": 1200,
        "height": 760,
        "data": {
            "quadrants": {
                "topLeft": "高价值 · 低成本",
                "topRight": "高价值 · 高成本",
                "bottomLeft": "低价值 · 低成本",
                "bottomRight": "低价值 · 高成本",
            },
            "points": [
                {"label": "搜索优化", "x": 2, "y": 9},
                {"label": "离线模式", "x": 7, "y": 8},
                {"label": "主题切换", "x": 2, "y": 4},
                {"label": "AI 助手", "x": 9, "y": 6},
                {"label": "日志上报", "x": 4, "y": 2},
            ],
        },
    },
    "heatmap": {
        "type": "heatmap",
        "title": "一周活跃度",
        "theme": "blueprint",
        "width": 1200,
        "height": 720,
        "data": {
            "rows": ["团队 A", "团队 B", "团队 C"],
            "columns": ["周一", "周二", "周三", "周四", "周五"],
            "values": [
                [3, 5, 8, 6, 4],
                [6, 7, 4, 9, 5],
                [2, 4, 6, 7, 8],
            ],
        },
    },
    "kanban": {
        "type": "kanban",
        "title": "研发看板",
        "theme": "light",
        "width": 1200,
        "height": 760,
        "data": {
            "columns": [
                {"title": "待办", "items": ["设计落地页", "补充单测", "整理文档"]},
                {"title": "进行中", "items": ["重构渲染层", "性能优化"]},
                {"title": "已完成", "items": ["搭建仓库", "发布 v1.0"]},
            ]
        },
    },
}


def sample_spec(chart_type: str) -> Dict[str, Any]:
    """Return an independent copy of a sample specification."""
    if chart_type not in SUPPORTED_TYPES:
        raise KeyError(
            f"No sample for '{chart_type}'. Available: {', '.join(SUPPORTED_TYPES)}"
        )
    return deepcopy(SAMPLES[chart_type])
