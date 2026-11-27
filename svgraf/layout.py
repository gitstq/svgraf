"""Deterministic layout algorithms.

All functions are pure and depend only on their inputs. Given the same
specification they always produce exactly the same coordinates, which makes
the engine safe to use in CI and for reproducible builds.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple, Set

Point = Tuple[float, float]


def layered_layout(
    nodes: Sequence[Dict[str, Any]],
    edges: Sequence[Dict[str, Any]],
    width: int,
    height: int,
) -> Tuple[Dict[str, Point], float, float]:
    """Assign left-to-right layers using a cycle-safe topological walk.

    Returns a mapping of node id to centre coordinate plus the chosen node
    size so renderers can clip connector lines against the same box.
    """
    ids = [str(node["id"]) for node in nodes]
    known = set(ids)
    outgoing: Dict[str, List[str]] = {node_id: [] for node_id in ids}
    indegree: Dict[str, int] = {node_id: 0 for node_id in ids}

    for edge in edges:
        source, target = str(edge["from"]), str(edge["to"])
        if source in known and target in known:
            outgoing[source].append(target)
            indegree[target] += 1

    queue = [node_id for node_id in ids if indegree[node_id] == 0]
    layers: List[List[str]] = []
    placed: Set[str] = set()
    while queue:
        layers.append(queue)
        placed.update(queue)
        following: List[str] = []
        for node_id in queue:
            for target in outgoing[node_id]:
                indegree[target] -= 1
                if indegree[target] == 0:
                    following.append(target)
        queue = following

    cyclic = [node_id for node_id in ids if node_id not in placed]
    if cyclic:
        layers.append(cyclic)

    margin = max(24.0, min(64.0, width / 20))
    layer_count = max(len(layers), 1)
    tallest = max((len(layer) for layer in layers), default=1)

    gap_x = max(20.0, min(90.0, (width - 2 * margin) / layer_count * 0.3))
    node_w = max(48.0, min(160.0, (width - 2 * margin) / layer_count - gap_x))
    gap_y = max(14.0, min(48.0, (height - 2 * margin) / tallest * 0.32))
    node_h = max(26.0, min(58.0, (height - 2 * margin) / tallest - gap_y))

    total_w = layer_count * node_w + (layer_count - 1) * gap_x
    start_x = (width - total_w) / 2 + node_w / 2

    positions: Dict[str, Point] = {}
    for layer_index, layer in enumerate(layers):
        x = start_x + layer_index * (node_w + gap_x)
        layer_h = len(layer) * node_h + (len(layer) - 1) * gap_y
        start_y = (height - layer_h) / 2 + node_h / 2
        for row_index, node_id in enumerate(layer):
            positions[node_id] = (x, start_y + row_index * (node_h + gap_y))

    return positions, node_w, node_h


def tree_layout(
    nodes: Sequence[Dict[str, Any]],
    width: int,
    height: int,
) -> Tuple[Dict[str, Point], List[Tuple[str, str]], float, float]:
    """Build a rooted tree from ``parent`` references and lay it out top-down."""
    ids = [str(node["id"]) for node in nodes]
    by_id = {str(node["id"]): node for node in nodes}
    children: Dict[str, List[str]] = {node_id: [] for node_id in ids}
    roots: List[str] = []

    for node_id in ids:
        parent = by_id[node_id].get("parent")
        if parent is None or str(parent) not in by_id or str(parent) == node_id:
            roots.append(node_id)
        else:
            children[str(parent)].append(node_id)

    if not roots:
        roots = [ids[0]]
    # Extra roots become children of the first one so the result stays a tree.
    for extra in roots[1:]:
        children[roots[0]].append(extra)

    weights: Dict[str, int] = {}

    def weight(node_id: str, seen: frozenset) -> int:
        if node_id in weights:
            return weights[node_id]
        kids = [kid for kid in children[node_id] if kid not in seen]
        if not kids:
            weights[node_id] = 1
            return 1
        total = sum(weight(kid, seen | {node_id}) for kid in kids)
        weights[node_id] = total
        return total

    total_weight = weight(roots[0], frozenset())
    max_depth = 1

    def depth_of(node_id: str, seen: frozenset) -> int:
        kids = [kid for kid in children[node_id] if kid not in seen]
        if not kids:
            return 1
        return 1 + max(depth_of(kid, seen | {node_id}) for kid in kids)

    max_depth = depth_of(roots[0], frozenset())

    margin = max(24.0, min(64.0, width / 20))
    unit_x = (width - 2 * margin) / max(total_weight, 1)
    node_w = max(44.0, min(150.0, unit_x * 0.78))
    gap_y = max(16.0, min(56.0, (height - 2 * margin) / max_depth * 0.35))
    node_h = max(24.0, min(52.0, (height - 2 * margin) / max_depth - gap_y))

    positions: Dict[str, Point] = {}

    def place(node_id: str, depth: int, left: float, seen: frozenset) -> None:
        kids = [kid for kid in children[node_id] if kid not in seen]
        span = weight(node_id, seen)
        x = margin + (left + span / 2) * unit_x
        y = margin + depth * (node_h + gap_y) + node_h / 2
        positions[node_id] = (x, y)
        cursor = left
        for kid in kids:
            place(kid, depth + 1, cursor, seen | {node_id})
            cursor += weight(kid, seen | {node_id})

    place(roots[0], 0, 0.0, frozenset())

    edges: List[Tuple[str, str]] = []
    for parent in ids:
        for kid in children[parent]:
            if kid in positions:
                edges.append((parent, kid))

    return positions, edges, node_w, node_h


def radial_layout(
    nodes: Sequence[Dict[str, Any]],
    width: int,
    height: int,
) -> Tuple[Dict[str, Point], List[Tuple[str, str]]]:
    """Place a mind map on concentric rings around its root."""
    ids = [str(node["id"]) for node in nodes]
    by_id = {str(node["id"]): node for node in nodes}
    children: Dict[str, List[str]] = {node_id: [] for node_id in ids}
    roots: List[str] = []

    for node_id in ids:
        parent = by_id[node_id].get("parent")
        if parent is None or str(parent) not in by_id or str(parent) == node_id:
            roots.append(node_id)
        else:
            children[str(parent)].append(node_id)

    if not roots:
        roots = [ids[0]]
    for extra in roots[1:]:
        children[roots[0]].append(extra)

    depth: Dict[str, int] = {}
    queue = [(roots[0], 0)]
    while queue:
        current, level = queue.pop(0)
        if current in depth:
            continue
        depth[current] = level
        for kid in children[current]:
            if kid not in depth:
                queue.append((kid, level + 1))
    for node_id in ids:
        depth.setdefault(node_id, 1)

    max_depth = max(depth.values(), default=1)
    centre_x, centre_y = width / 2, height / 2
    radius_limit = min(width, height) / 2 - 48

    levels: Dict[int, List[str]] = {}
    for node_id, level in depth.items():
        if level > 0:
            levels.setdefault(level, []).append(node_id)

    positions: Dict[str, Point] = {roots[0]: (centre_x, centre_y)}
    for level, members in levels.items():
        ring_radius = radius_limit * level / max(max_depth, 1)
        offset = -math.pi / 2 + (0.15 if level % 2 else 0)
        for index, node_id in enumerate(members):
            angle = offset + 2 * math.pi * index / len(members)
            positions[node_id] = (
                centre_x + ring_radius * math.cos(angle),
                centre_y + ring_radius * math.sin(angle),
            )

    edges = [
        (parent, kid)
        for parent in ids
        for kid in children[parent]
        if parent in positions and kid in positions
    ]
    return positions, edges


def grid_layout(
    count: int,
    width: int,
    height: int,
    columns: Optional[int] = None,
    margin: float = 48.0,
) -> List[Point]:
    """Distribute ``count`` centres evenly over a grid."""
    if count <= 0:
        return []
    if columns is None:
        columns = max(1, math.ceil(math.sqrt(count * width / max(height, 1))))
    columns = min(columns, count)
    rows = math.ceil(count / columns)
    cell_w = (width - 2 * margin) / columns
    cell_h = (height - 2 * margin) / rows
    return [
        (
            margin + (index % columns + 0.5) * cell_w,
            margin + (index // columns + 0.5) * cell_h,
        )
        for index in range(count)
    ]


def linear_scale(
    value: float,
    domain_min: float,
    domain_max: float,
    range_min: float,
    range_max: float,
) -> float:
    """Map a value from a linear domain into a linear range."""
    if domain_max == domain_min:
        return (range_min + range_max) / 2
    ratio = (value - domain_min) / (domain_max - domain_min)
    return range_min + ratio * (range_max - range_min)
