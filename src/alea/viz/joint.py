"""Heatmap of a joint table P(X = x, Y = y)."""

from __future__ import annotations

import numpy as np

from alea.viz.common import Figure, new, save


def plot_joint(
    xs: list, ys: list, table: list[list[float]], labels: list[list[str]], title: str, out_dir
) -> Figure:
    fig, ax = new(figsize=(1.6 + 0.9 * len(ys), 1.4 + 0.6 * len(xs)))
    arr = np.array(table, dtype=float)
    ax.imshow(arr, cmap="Blues", vmin=0, vmax=max(arr.max(), 1e-9))
    ax.set_xticks(range(len(ys)), [str(y) for y in ys])
    ax.set_yticks(range(len(xs)), [str(x) for x in xs])
    ax.set_xlabel("Y")
    ax.set_ylabel("X")
    for i in range(len(xs)):
        for j in range(len(ys)):
            ax.text(
                j,
                i,
                labels[i][j],
                ha="center",
                va="center",
                fontsize=9,
                color="black" if arr[i, j] < 0.6 * arr.max() else "white",
            )
    ax.set_title(title)
    spec = {
        "type": "joint",
        "title": title,
        "x": [str(x) for x in xs],
        "y": [str(y) for y in ys],
        "table": labels,
    }
    return save(fig, out_dir, "joint", spec, f"Joint law: {title}")
