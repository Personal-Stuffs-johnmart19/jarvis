#!/usr/bin/env python3
"""Render Jarvis repository and folder relationship graphs as standalone, selectable SVGs."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from html import escape
from pathlib import Path
import re
import subprocess
import sys

from visual_map_graphs import GRAPHS, Graph, Node


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / ".github" / "assets"
MAPS_DOC = ROOT / "docs" / "MAPS.md"
RAW = "https://raw.githubusercontent.com/Personal-Stuffs-johnmart19/jarvis/main/.github/assets/"
WIDTH = 880
MARGIN = 22
ROW_PITCH = 78
TOP_CENTER = 51
PORT_SPACING = 10
BEND_SPACING = 9
BEND_INSET = 15
STYLE = """    svg {
      font-family: "Segoe UI", system-ui, -apple-system, BlinkMacSystemFont, Arial, sans-serif;
    }
    text { user-select: text; -webkit-user-select: text; cursor: text; }
    .frame { fill: #101318; stroke: #303840; }
    .node { fill: #1a2028; stroke: #4b5969; }
    .first .node { fill: #1b222c; stroke: #5b7089; }
    .last .node { fill: #192521; stroke: #516c61; }
    .label { fill: #eef2f5; font-weight: 650; }
    .detail { fill: #bfccd7; }
    .edge, .arrow {
      fill: none;
      stroke: #9aa8b6;
      stroke-width: 1.7px;
      stroke-linecap: round;
      stroke-linejoin: round;
    }
    .verb { fill: #c3ced9; text-anchor: middle; }"""


@dataclass(frozen=True)
class PlacedNode:
    node: Node
    column: int
    x: int
    y: int
    width: int

    @property
    def right(self) -> int:
        return self.x + self.width

    @property
    def height(self) -> int:
        return max(50, 36 + 16 * len(self.node.paths))


def estimate_text_width(value: str, font_size: float, bold: bool = False) -> float:
    """Conservative pixel width estimate for Segoe UI / system-ui to prevent overflow."""
    scale = 0.56 if bold else 0.53
    wide = sum(1 for ch in value if ch in "MW@#%&")
    narrow = sum(1 for ch in value if ch in "ilIjtfr.,:;!'|()[]/\\- ")
    normal = len(value) - wide - narrow
    return (wide * 0.85 + normal * scale + narrow * 0.34) * font_size


def map_titles() -> dict[str, str]:
    sections = re.split(r"(?m)(?=^## )", MAPS_DOC.read_text(encoding="utf-8"))
    titles = {}
    for section in sections:
        heading = section.splitlines()[0].lstrip("# ").strip()
        href = re.search(
            r"(?m)^\[Standalone SVG\]\(" + re.escape(RAW) + r"([a-z-]+)\.svg\)$",
            section,
        )
        if not href or sum(line.startswith("|") for line in section.splitlines()) < 3:
            raise ValueError(f"missing standalone SVG link or lookup table in {heading}")
        name = href.group(1)
        if name in titles:
            raise ValueError(f"duplicate map entry for {name}")
        titles[name] = "Jarvis desktop assistant overview" if name == "hero" else heading
    if titles.keys() != GRAPHS.keys():
        missing = sorted(GRAPHS.keys() - titles.keys())
        extra = sorted(titles.keys() - GRAPHS.keys())
        raise ValueError(f"docs/MAPS.md must link each graph once (missing={missing}, extra={extra})")
    return titles


def text(kind: str, x: int, y: int, size: str, lines: tuple[str, ...]) -> str:
    content = "".join(
        f'<tspan x="{x}" dy="{0 if i == 0 else 16}">{escape(row)}</tspan>'
        for i, row in enumerate(lines)
    )
    return f'<text class="{kind}" x="{x}" y="{y}" font-size="{size}">{content}</text>'


def node_svg(name: str, placed: PlacedNode, last: int) -> list[str]:
    label, paths = placed.node.label, placed.node.paths
    inner_width = placed.width - 24
    if estimate_text_width(label, 16.0, bold=True) > inner_width:
        raise ValueError(
            f"{name}: label {label!r} may overflow node width {placed.width} (inner {inner_width})"
        )
    for row in paths:
        if estimate_text_width(row, 13.5, bold=False) > inner_width:
            raise ValueError(
                f"{name}: detail {row!r} may overflow node width {placed.width} (inner {inner_width})"
            )
    height = placed.height
    y = placed.y - height // 2
    label_y = y + 22 if paths else placed.y + 5
    x = placed.x + 12
    tone = "first" if placed.column == 0 else "last" if placed.column == last else "middle"
    parts = [
        f'<g class="{tone}" role="graphics-symbol" aria-label="{escape(", ".join((label, *paths)))}">',
        f'<rect class="node" x="{placed.x}" y="{y}" width="{placed.width}" height="{height}" rx="7"/>',
        text("label", x, label_y, "16", (label,)),
    ]
    if paths:
        parts.append(text("detail", x, label_y + 19, "13.5", paths))
    return [*parts, "</g>"]


def connection_ports(
    peers: dict[str, list[str]], placed: dict[str, PlacedNode],
) -> dict[str, dict[str, int]]:
    ports = {}
    for name, neighbors in peers.items():
        node_item = placed[name]
        ordered = sorted(neighbors, key=lambda neighbor: placed[neighbor].y)
        span = (len(ordered) - 1) * PORT_SPACING
        first = node_item.y - span // 2
        room = node_item.height // 2 - 9
        for i, peer in enumerate(ordered):
            offset = i * PORT_SPACING
            if placed[peer].y == node_item.y and max(offset, span - offset) <= room:
                first = node_item.y - offset
                break
        ports[name] = {peer: first + i * PORT_SPACING for i, peer in enumerate(ordered)}
    return ports


def bend_inset(near_y: int, far_y: int, peer_rows: list[int]) -> int:
    # The outermost branch turns closest to the node. Inner branches nest inside it.
    outer_branches = sum((far_y - near_y) * (peer - far_y) > 0 for peer in peer_rows)
    return BEND_INSET + outer_branches * BEND_SPACING


def edge_svg(
    source: PlacedNode, target: PlacedNode,
    start_y: int, end_y: int, inset: int, merge: bool,
) -> tuple[str, int, int, int]:
    start, end = source.right, target.x - 5
    if start_y == end_y:
        path = f"M{start} {start_y}H{end}"
        caption_x = (start + end) // 2
        caption_y = start_y
        seg_len = end - start
    else:
        bend = end - inset if merge else start + inset
        radius = min(6, abs(end_y - start_y) // 2)
        rise = radius if end_y > start_y else -radius
        path = (
            f"M{start} {start_y}H{bend - radius}"
            f"Q{bend} {start_y} {bend} {start_y + rise}"
            f"V{end_y - rise}Q{bend} {end_y} {bend + radius} {end_y}H{end}"
        )
        if merge:
            caption_x = (start + bend - radius) // 2
            caption_y = start_y
            seg_len = (bend - radius) - start
        else:
            caption_x = (bend + radius + end) // 2
            caption_y = end_y
            seg_len = end - (bend + radius)
    return f'<path class="edge" d="{path}" marker-end="url(#arrowhead)"/>', caption_x, caption_y, seg_len


def layout(graph: Graph) -> tuple[dict[str, PlacedNode], int]:
    widths = graph.widths or (190,) * len(graph.columns)
    if len(graph.columns) != len(widths):
        raise ValueError("each graph column must have one width")
    gap = (WIDTH - 2 * MARGIN - sum(widths)) // (len(graph.columns) - 1)
    if gap < 50:
        raise ValueError(f"insufficient gutter for graph edges (gap={gap})")
    x = MARGIN
    span = ROW_PITCH * (max(map(len, graph.columns)) - 1)
    placed = {}
    for column, (nodes, width) in enumerate(zip(graph.columns, widths)):
        for i, node_item in enumerate(nodes):
            offset = span // 2 if len(nodes) == 1 else span * i // (len(nodes) - 1)
            if node_item.key in placed:
                raise ValueError(f"duplicate graph node {node_item.key}")
            placed[node_item.key] = PlacedNode(node_item, column, x, TOP_CENTER + offset, width)
        x += width + gap
    return placed, span + 2 * TOP_CENTER


def render(name: str, title: str, graph: Graph) -> str:
    placed, height = layout(graph)
    edges, captions, description = [], [], []
    connections = set()
    used = set()
    outbound, inbound = defaultdict(list), defaultdict(list)
    for start, end, _ in graph.edges:
        outbound[start].append(end)
        inbound[end].append(start)
    outgoing = connection_ports(outbound, placed)
    incoming = connection_ports(inbound, placed)
    for start, end, verb in graph.edges:
        source, target = placed[start], placed[end]
        if target.column != source.column + 1 or (start, end) in connections:
            raise ValueError(f"{name}: invalid or duplicated edge {start} to {end}")
        connections.add((start, end))
        used.update((start, end))
        start_y, end_y = outgoing[start][end], incoming[end][start]
        merge = len(inbound[end]) > 1
        if merge:
            peers = [outgoing[peer][end] for peer in inbound[end]]
            inset = bend_inset(end_y, start_y, peers)
        else:
            peers = [incoming[peer][start] for peer in outbound[start]]
            inset = bend_inset(start_y, end_y, peers)
        path, x, y, seg_len = edge_svg(source, target, start_y, end_y, inset, merge)
        edges.append(path)
        if verb:
            verb_width = estimate_text_width(verb, 12.5, bold=False)
            if verb_width > seg_len - 10:
                raise ValueError(
                    f"{name}: verb {verb!r} ({verb_width:.1f}px) exceeds segment clearance ({seg_len - 10}px)"
                )
            captions.append(text("verb", x, y - 9, "12.5", (verb,)))
        connection = f"{source.node.label} -> {target.node.label}"
        description.append(connection + (f" ({verb})" if verb else ""))
    if used != placed.keys():
        raise ValueError(f"{name}: unconnected nodes {placed.keys() - used}")
    last = len(graph.columns) - 1
    nodes = [element for item in placed.values() for element in node_svg(name, item, last)]
    return "\n".join([
        "<!-- Generated by tools/render_visual_maps.py. Edit tools/visual_map_graphs.py. -->",
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" role="graphics-document document" '
        'aria-labelledby="graph-title graph-desc">',
        f'  <title id="graph-title">{escape(title)}</title>',
        f'  <desc id="graph-desc">{escape(". ".join(description))}.</desc>',
        "  <style>", STYLE, "  </style>",
        '  <defs><marker id="arrowhead" markerUnits="userSpaceOnUse" viewBox="0 0 10 10" '
        'refX="9" refY="5" markerWidth="10" markerHeight="10" orient="auto">'
        '<path class="arrow" d="M2 2 9 5 2 8"/></marker></defs>',
        f'  <rect class="frame" x="1" y="1" width="{WIDTH - 2}" height="{height - 2}" rx="10"/>',
        *("  " + element for element in (*edges, *captions, *nodes)),
        "</svg>",
        "",
    ])


def check_links(expected: set[str]) -> list[str]:
    files = subprocess.check_output(
        ["git", "ls-files", "-z", "--", "*.md"], cwd=ROOT, text=True
    ).strip(chr(0)).split(chr(0))
    # Include newly created untracked docs/MAPS.md if not staged yet
    rel_maps = str(MAPS_DOC.relative_to(ROOT)).replace("\\", "/")
    if rel_maps not in files and MAPS_DOC.is_file():
        files.append(rel_maps)
    images = re.compile(r"!\[[^\]\n]+\]\(([^()\n]*\.github/assets/([a-z-]+\.svg))\)")
    found = set()
    errors = []
    for file in files:
        if not file:
            continue
        path = ROOT / file
        if not path.is_file():
            continue
        doc = path.read_text(encoding="utf-8")
        for image in images.finditer(doc):
            relative, asset = image.groups()
            if asset not in expected:
                continue
            found.add(asset)
            wrapped = image.start() > 0 and doc[image.start() - 1:image.start()] == "["
            if wrapped or (path.parent / relative).resolve() != (ASSETS / asset).resolve():
                errors.append(f"{file}: use a plain relative SVG preview for {asset}")
    for asset in sorted(expected - found):
        errors.append(f"{asset}: graph is missing from the guides")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check generated SVGs and previews")
    args = parser.parse_args()
    ASSETS.mkdir(parents=True, exist_ok=True)
    errors = []
    for name, title in map_titles().items():
        target = ASSETS / f"{name}.svg"
        rendered = render(name, title, GRAPHS[name])
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != rendered:
                errors.append(f"Regenerate {target.name}")
        else:
            target.write_text(rendered, encoding="utf-8", newline="\n")
    if args.check:
        errors.extend(check_links({f"{name}.svg" for name in GRAPHS}))
    for error in errors:
        print(error, file=sys.stderr)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
