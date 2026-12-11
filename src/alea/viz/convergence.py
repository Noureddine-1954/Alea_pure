"""Running frequency (or mean) of a simulation against the exact value."""

from __future__ import annotations

from alea.viz.common import ACCENT, SHADE, Figure, new, save


def plot_convergence(
    checkpoints: list[int], running: list[float], exact: float | None, title: str, out_dir
) -> Figure:
    fig, ax = new()
    ax.plot(checkpoints, running, color=ACCENT, linewidth=1.5, label="simulation")
    if exact is not None:
        ax.axhline(exact, color=SHADE, linestyle="--", linewidth=1.5, label=f"exact = {exact:.6g}")
    ax.set_xscale("log")
    ax.set_xlabel("n")
    ax.set_ylabel("running value")
    ax.legend()
    ax.set_title(title)
    spec = {
        "type": "convergence",
        "title": title,
        "n": checkpoints[-1],
        "final": round(running[-1], 6),
        "exact": exact,
    }
    return save(fig, out_dir, "convergence", spec, f"Convergence: {title}")
