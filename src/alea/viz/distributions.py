"""PMF bars, CDF steps and PDF curves, with an optional shaded range."""

from __future__ import annotations

import numpy as np
import sympy as sp

from alea.viz.common import ACCENT, INK, MUTED, SHADE, Figure, new, save


def plot_pmf(
    points: list[tuple[float, float]], title: str, out_dir, shade=None, xlabel="k"
) -> Figure:
    fig, ax = new()
    xs, ps = zip(*points, strict=True)
    colors = [SHADE if shade and shade[0] <= x <= shade[1] else ACCENT for x in xs]
    ax.bar(xs, ps, width=0.6, color=colors, edgecolor=INK, linewidth=0.5)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("P(X = k)")
    ax.set_title(title)
    if len(xs) <= 25:
        ax.set_xticks(xs)
    spec = {
        "type": "pmf",
        "title": title,
        "x": list(xs),
        "p": [round(p, 10) for p in ps],
        "shade": shade,
    }
    return save(fig, out_dir, "pmf", spec, f"PMF: {title}")


def plot_cdf_discrete(points: list[tuple[float, float]], title: str, out_dir) -> Figure:
    fig, ax = new()
    xs, ps = zip(*points, strict=True)
    F = np.cumsum(ps)
    lo, hi = xs[0] - 1, xs[-1] + 1
    edges = [lo, *xs, hi]
    vals = [0.0, *F]
    for i in range(len(vals)):
        ax.hlines(vals[i], edges[i], edges[i + 1], color=ACCENT, linewidth=2)
    ax.plot(xs, F, "o", color=ACCENT)
    ax.plot(xs, [0.0, *F[:-1]], "o", mfc="white", color=ACCENT)
    ax.set_ylim(-0.05, 1.05)
    ax.set_xlabel("x")
    ax.set_ylabel("F(x) = P(X ≤ x)")
    ax.set_title(title)
    spec = {"type": "cdf", "title": title, "x": list(xs), "F": [round(float(v), 10) for v in F]}
    return save(fig, out_dir, "cdf", spec, f"CDF: {title}")


def plot_curve(
    expr: sp.Expr, x: sp.Symbol, lo: float, hi: float, title: str, out_dir, kind="pdf", shade=None
) -> Figure:
    fig, ax = new()
    f = sp.lambdify(x, expr, "numpy")
    xs = np.linspace(lo, hi, 600)
    with np.errstate(all="ignore"):
        ys = np.broadcast_to(np.asarray(f(xs), dtype=float), xs.shape).copy()
    ys[~np.isfinite(ys)] = 0.0
    if kind == "cdf":  # numeric running integral of the density on the grid
        ys = np.concatenate([[0.0], np.cumsum((ys[1:] + ys[:-1]) / 2 * np.diff(xs))])
    ax.plot(xs, ys, color=ACCENT, linewidth=2)
    if shade:
        a, b = max(shade[0], lo), min(shade[1], hi)
        m = (xs >= a) & (xs <= b)
        ax.fill_between(xs[m], 0, ys[m], color=SHADE, alpha=0.5)
    ax.axhline(0, color=MUTED, linewidth=0.8)
    ax.set_xlabel("x")
    ax.set_ylabel("f(x)" if kind == "pdf" else "F(x)")
    ax.set_title(title)
    spec = {"type": kind, "title": title, "xlim": [round(lo, 6), round(hi, 6)], "shade": shade}
    return save(fig, out_dir, kind, spec, f"{kind.upper()}: {title}")
