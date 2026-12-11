"""Paired statistics: McNemar, family-resampling bootstrap, Cohen's kappa, Beta posterior, Brier."""

from __future__ import annotations

from collections import defaultdict

import numpy as np
from statsmodels.stats.contingency_tables import mcnemar as _mcnemar
from statsmodels.stats.inter_rater import cohens_kappa


def paired(rows: list[dict], model: str, a: str, b: str) -> list[tuple[str, bool, bool]]:
    """(family, correct in a, correct in b) for problems graded in both settings."""
    get = defaultdict(dict)
    for r in rows:
        if r["model"] == model and r["expected_status"] == "answered":
            get[r["problem_id"]][r["setting"]] = (r["family"], r["correct"])
    return [(v[a][0], v[a][1], v[b][1]) for v in get.values() if a in v and b in v]


def mcnemar(pairs: list[tuple[str, bool, bool]]) -> dict:
    b = sum(x and not y for _, x, y in pairs)
    c = sum(y and not x for _, x, y in pairs)
    both = sum(x and y for _, x, y in pairs)
    neither = len(pairs) - b - c - both
    res = _mcnemar([[both, b], [c, neither]], exact=True)
    return {"n": len(pairs), "a_only": b, "b_only": c, "p_value": float(res.pvalue)}


def bootstrap_diff(
    pairs: list[tuple[str, bool, bool]], n_boot: int = 10_000, seed: int = 0
) -> dict:
    """Accuracy(a) - accuracy(b) with a 95% interval, resampling whole families."""
    fams: dict[str, list[tuple[bool, bool]]] = defaultdict(list)
    for f, x, y in pairs:
        fams[f].append((x, y))
    keys = sorted(fams)
    if not keys:
        return {"diff": None, "lo": None, "hi": None}
    arr = [np.array(fams[k], dtype=float) for k in keys]
    sums = np.array([a.sum(0) for a in arr])  # per family (sum a, sum b)
    cnt = np.array([len(a) for a in arr])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(keys), (n_boot, len(keys)))
    s = sums[idx].sum(1)
    n = cnt[idx].sum(1)
    diffs = (s[:, 0] - s[:, 1]) / n
    point = (sums[:, 0].sum() - sums[:, 1].sum()) / cnt.sum()
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return {"diff": float(point), "lo": float(lo), "hi": float(hi), "families": len(keys)}


def kappa(a: list[bool], b: list[bool]) -> float:
    t = np.zeros((2, 2))
    for x, y in zip(a, b, strict=True):
        t[int(x), int(y)] += 1
    return float(cohens_kappa(t).kappa)


def beta_posterior(successes: int, failures: int) -> dict:
    a, b = 1 + successes, 1 + failures
    return {"alpha": a, "beta": b, "mean": a / (a + b)}


def brier(predicted: list[float], outcomes: list[bool]) -> float:
    p, o = np.array(predicted, dtype=float), np.array(outcomes, dtype=float)
    return float(((p - o) ** 2).mean())
