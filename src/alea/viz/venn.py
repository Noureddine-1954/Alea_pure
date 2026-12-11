"""Venn diagrams for 2 or 3 sets, regions labelled with their exclusive sizes."""

from __future__ import annotations

from matplotlib.patches import Circle

from alea.viz.common import ACCENT, INK, SHADE, Figure, new, save

CENTERS = {2: [(-0.55, 0), (0.55, 0)], 3: [(-0.55, 0.35), (0.55, 0.35), (0, -0.55)]}
COLORS = [ACCENT, SHADE, "#10b981"]


def plot_venn(
    names: list[str], regions: dict[str, str], title: str, out_dir, universe: str | None = None
) -> Figure:
    """regions: exclusive region sizes keyed by member sets, e.g. {'A': '12', 'A&B': '8', 'B': '7'}."""
    k = len(names)
    fig, ax = new(figsize=(5.2, 4.4))
    ax.set_aspect("equal")
    ax.axis("off")
    for (cx, cy), name, col in zip(CENTERS[k], names, COLORS, strict=False):
        ax.add_patch(Circle((cx, cy), 1.0, facecolor=col, alpha=0.25, edgecolor=col, linewidth=2))
        ax.text(
            cx * 1.9,
            cy * 1.6 + (0.9 if cy >= 0 else -1.0),
            name,
            fontsize=13,
            color=INK,
            ha="center",
        )
    pos2 = {"A": (-1.0, 0), "B": (1.0, 0), "A&B": (0, 0)}
    pos3 = {
        "A": (-0.95, 0.6),
        "B": (0.95, 0.6),
        "C": (0, -1.05),
        "A&B": (0, 0.75),
        "A&C": (-0.55, -0.35),
        "B&C": (0.55, -0.35),
        "A&B&C": (0, 0.05),
    }
    canon = dict(zip(["A", "B", "C"], names, strict=False))
    pos = pos2 if k == 2 else pos3
    for key, (x, y) in pos.items():
        real = "&".join(canon[c] for c in key.split("&"))
        if real in regions:
            ax.text(x, y, str(regions[real]), ha="center", va="center", fontsize=11, color=INK)
    if universe is not None:
        ax.text(-1.9, -1.75 if k == 3 else -1.2, f"Ω: {universe}", fontsize=10, color=INK)
    ax.set_xlim(-2.0, 2.0)
    ax.set_ylim(-1.9 if k == 3 else -1.4, 1.7)
    ax.set_title(title)
    spec = {"type": "venn", "title": title, "sets": names, "regions": regions, "universe": universe}
    return save(fig, out_dir, "venn", spec, f"Venn: {title}")
