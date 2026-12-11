"""Probability trees: each node lists its children with branch probabilities."""

from __future__ import annotations

from alea.viz.common import ACCENT, INK, Figure, new, save


def _leaves(node) -> int:
    kids = node.get("children") or []
    return max(1, sum(_leaves(k) for k in kids))


def _depth(node) -> int:
    kids = node.get("children") or []
    return 1 + max((_depth(k) for k in kids), default=0)


def plot_tree(root: dict, title: str, out_dir) -> Figure:
    """root = {"label": "", "children": [{"label": "A", "p": "1/3", "children": [...]}, ...]}."""
    depth = _depth(root)
    fig, ax = new(figsize=(1.8 + 2.2 * depth, 1.0 + 0.55 * _leaves(root)))
    ax.axis("off")
    paths: list[dict] = []

    def draw(node, x, y0, y1, prob_path):
        y = (y0 + y1) / 2
        ax.plot(x, y, "o", color=INK, markersize=4)
        if node.get("label"):
            ax.text(x + 0.08, y + 0.15, node["label"], fontsize=10, color=INK)
        kids = node.get("children") or []
        if not kids:
            paths.append(
                {"path": [p for _, p in prob_path], "labels": [lbl for lbl, _ in prob_path]}
            )
        total = sum(_leaves(k) for k in kids)
        cur = y0
        for k in kids:
            h = (y1 - y0) * _leaves(k) / total
            ky = cur + h / 2
            ax.plot([x, x + 2], [y, ky], color=ACCENT, linewidth=1.2)
            ax.text(
                x + 1,
                (y + ky) / 2 + 0.12,
                str(k.get("p", "")),
                fontsize=9,
                color=ACCENT,
                ha="center",
            )
            draw(k, x + 2, cur, cur + h, prob_path + [(k.get("label", ""), str(k.get("p", "")))])
            cur += h

    n = _leaves(root)
    draw(root, 0, 0, n, [])
    ax.set_xlim(-0.3, 2 * (depth - 1) + 1.2)
    ax.set_ylim(-0.3, n + 0.3)
    ax.invert_yaxis()
    ax.set_title(title)
    spec = {"type": "tree", "title": title, "depth": depth - 1, "leaves": n, "paths": paths}
    return save(fig, out_dir, "tree", spec, f"Tree: {title}")
