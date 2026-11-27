"""Chart specification: parsing, defaults and structural validation.

A specification is plain JSON. The ``data`` object is intentionally kept
generic so each chart type can define the shape it needs while sharing one
validation entry point.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List

from .theme import THEMES

__all__ = ["SUPPORTED_TYPES", "ChartSpec"]

SUPPORTED_TYPES: tuple = (
    "flowchart",
    "tree",
    "org",
    "mindmap",
    "sequence",
    "state",
    "timeline",
    "gantt",
    "bar",
    "line",
    "pie",
    "quadrant",
    "heatmap",
    "kanban",
)


@dataclass
class ChartSpec:
    """Validated input for one chart rendering operation."""

    type: str
    title: str = ""
    theme: str = "light"
    width: int = 1200
    height: int = 800
    data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, raw: Dict[str, Any]) -> "ChartSpec":
        """Build a ChartSpec from a parsed JSON object.

        Unknown top-level keys are ignored so that specifications stay
        forward compatible with future releases.
        """
        if not isinstance(raw, dict):
            raise ValueError("Chart specification must be a JSON object")
        if "type" not in raw:
            raise ValueError("Chart specification is missing required field 'type'")
        data = raw.get("data", {})
        if not isinstance(data, dict):
            raise ValueError("Field 'data' must be an object")
        return cls(
            type=str(raw["type"]),
            title=str(raw.get("title", "")),
            theme=str(raw.get("theme", "light")),
            width=int(raw.get("width", 1200)),
            height=int(raw.get("height", 800)),
            data=data,
        )

    # -- validation helpers ------------------------------------------

    @staticmethod
    def _list(errors: List[str], data: Dict[str, Any], key: str, where: str) -> List[Any]:
        value = data.get(key)
        if not isinstance(value, list) or not value:
            errors.append(f"{where}: field '{key}' must be a non-empty array")
            return []
        return value

    @staticmethod
    def _records(
        errors: List[str],
        data: Dict[str, Any],
        key: str,
        where: str,
        fields: tuple,
        allow_empty: bool = False,
    ) -> List[Dict[str, Any]]:
        if allow_empty:
            items = data.get(key)
            if not isinstance(items, list):
                errors.append(f"{where}: field '{key}' must be an array")
                return []
        else:
            items = ChartSpec._list(errors, data, key, where)
        valid: List[Dict[str, Any]] = []
        for index, item in enumerate(items):
            label = f"{where}.{key}[{index}]"
            if not isinstance(item, dict):
                errors.append(f"{label} must be an object")
                continue
            for name in fields:
                if name not in item:
                    errors.append(f"{label} is missing required field '{name}'")
            valid.append(item)
        return valid

    def validate(self) -> List[str]:
        """Return a list of human-readable validation errors (empty is valid)."""
        errors: List[str] = []

        if self.type not in SUPPORTED_TYPES:
            errors.append(
                f"Unknown chart type '{self.type}'. Available: {', '.join(SUPPORTED_TYPES)}"
            )
        if self.theme not in THEMES:
            errors.append(
                f"Unknown theme '{self.theme}'. Available: {', '.join(sorted(THEMES))}"
            )
        if not (100 <= self.width <= 10000):
            errors.append("Field 'width' must be between 100 and 10000")
        if not (100 <= self.height <= 10000):
            errors.append("Field 'height' must be between 100 and 10000")

        if self.type not in SUPPORTED_TYPES:
            return errors

        data = self.data
        where = self.type

        if self.type == "flowchart":
            nodes = self._records(errors, data, "nodes", where, ("id", "label"))
            ids = {str(n.get("id")) for n in nodes if isinstance(n, dict)}
            edges = self._records(errors, data, "edges", where, ("from", "to"), allow_empty=True)
            for index, edge in enumerate(edges):
                for side in ("from", "to"):
                    if str(edge.get(side)) not in ids:
                        errors.append(
                            f"{where}.edges[{index}].{side} references unknown node "
                            f"'{edge.get(side)}'"
                        )

        elif self.type in ("tree", "org", "mindmap"):
            nodes = self._records(errors, data, "nodes", where, ("id", "label"))
            ids = {str(n.get("id")) for n in nodes if isinstance(n, dict)}
            for index, node in enumerate(nodes):
                parent = node.get("parent")
                if parent is not None and str(parent) not in ids:
                    errors.append(
                        f"{where}.nodes[{index}].parent references unknown node '{parent}'"
                    )
                if parent is not None and str(parent) == str(node.get("id")):
                    errors.append(f"{where}.nodes[{index}] cannot be its own parent")

        elif self.type == "sequence":
            actors = self._records(errors, data, "actors", where, ("id", "label"))
            ids = {str(a.get("id")) for a in actors if isinstance(a, dict)}
            messages = self._records(errors, data, "messages", where, ("from", "to", "label"), allow_empty=True)
            for index, message in enumerate(messages):
                for side in ("from", "to"):
                    if str(message.get(side)) not in ids:
                        errors.append(
                            f"{where}.messages[{index}].{side} references unknown actor "
                            f"'{message.get(side)}'"
                        )

        elif self.type == "state":
            states = self._records(errors, data, "states", where, ("id", "label"))
            ids = {str(s.get("id")) for s in states if isinstance(s, dict)}
            transitions = self._records(errors, data, "transitions", where, ("from", "to"), allow_empty=True)
            for index, transition in enumerate(transitions):
                for side in ("from", "to"):
                    if str(transition.get(side)) not in ids:
                        errors.append(
                            f"{where}.transitions[{index}].{side} references unknown state "
                            f"'{transition.get(side)}'"
                        )

        elif self.type == "timeline":
            self._records(errors, data, "events", where, ("label",))

        elif self.type == "gantt":
            tasks = self._records(errors, data, "tasks", where, ("name", "start", "end"))
            for index, task in enumerate(tasks):
                if str(task.get("end")) < str(task.get("start")):
                    errors.append(f"{where}.tasks[{index}] has end before start")

        elif self.type in ("bar", "line"):
            self._list(errors, data, "categories", where)
            series = self._records(errors, data, "series", where, ("name", "values"))
            categories = data.get("categories", [])
            for index, item in enumerate(series):
                values = item.get("values")
                if not isinstance(values, list) or not values:
                    errors.append(f"{where}.series[{index}].values must be a non-empty array")
                    continue
                if len(values) != len(categories):
                    errors.append(
                        f"{where}.series[{index}].values has {len(values)} entries but "
                        f"there are {len(categories)} categories"
                    )
                for pos, value in enumerate(values):
                    if not isinstance(value, (int, float)) or isinstance(value, bool):
                        errors.append(
                            f"{where}.series[{index}].values[{pos}] must be a number"
                        )

        elif self.type == "pie":
            items = self._records(errors, data, "items", where, ("label", "value"))
            for index, item in enumerate(items):
                value = item.get("value")
                if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
                    errors.append(f"{where}.items[{index}].value must be a non-negative number")

        elif self.type == "quadrant":
            points = self._records(errors, data, "points", where, ("label", "x", "y"))
            for index, point in enumerate(points):
                for axis in ("x", "y"):
                    value = point.get(axis)
                    if not isinstance(value, (int, float)) or isinstance(value, bool):
                        errors.append(f"{where}.points[{index}].{axis} must be a number")

        elif self.type == "heatmap":
            self._list(errors, data, "rows", where)
            self._list(errors, data, "columns", where)
            matrix = data.get("values")
            if not isinstance(matrix, list) or not matrix:
                errors.append(f"{where}: field 'values' must be a non-empty 2D array")
            else:
                for r, row in enumerate(matrix):
                    if not isinstance(row, list):
                        errors.append(f"{where}.values[{r}] must be an array")
                        continue
                    for c, value in enumerate(row):
                        if not isinstance(value, (int, float)) or isinstance(value, bool):
                            errors.append(f"{where}.values[{r}][{c}] must be a number")

        elif self.type == "kanban":
            columns = self._records(errors, data, "columns", where, ("title", "items"))
            for index, column in enumerate(columns):
                if not isinstance(column.get("items"), list):
                    errors.append(f"{where}.columns[{index}].items must be an array")

        return errors
