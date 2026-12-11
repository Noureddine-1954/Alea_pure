"""Chapter 2 keys: enumeration / Fraction formulas; checks by Monte Carlo (numpy)."""

from fractions import Fraction as F
from itertools import product
from math import comb

import numpy as np

from alea.bench.keys import Check, frac, key, mc

OPS = {"=": np.equal, ">=": np.greater_equal, "<=": np.less_equal}
PYOPS = {"=": lambda a, b: a == b, ">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b}


def _hand(rng, m, deck, draw):
    """Indices of `draw` cards drawn without replacement from `deck`, for m hands (vectorised)."""
    return np.argsort(rng.random((m, deck), dtype=np.float32), axis=1)[:, :draw]


@key("ch2-dice-sum")
def _():
    def k(p):
        hits = sum(1 for a, b in product(range(1, 7), repeat=2) if PYOPS[p["op"]](a + b, p["s"]))
        return frac(F(hits, 36))

    def c(p, n, rng):
        return mc(
            lambda r, m: OPS[p["op"]](r.integers(1, 7, m) + r.integers(1, 7, m), p["s"]), n, rng
        )

    return k, c


@key("ch2-coins-exactly")
def _():
    def k(p):
        return frac(F(comb(p["n"], p["k"]), 2 ** p["n"]))

    def c(p, n, rng):
        return mc(
            lambda r, m: r.integers(0, 2, (m, p["n"]), dtype=np.int8).sum(1) == p["k"], n, rng
        )

    return k, c


@key("ch2-cards-ace")
def _():
    def k(p):  # 32-card deck, 4 aces; at least one ace in h cards
        return frac(1 - F(comb(28, p["h"]), comb(32, p["h"])))

    def c(p, n, rng):
        return mc(lambda r, m: (_hand(r, m, 32, p["h"]) < 4).any(1), n, rng)

    return k, c


@key("ch2-urn-same-color")
def _():
    def k(p):
        r, b = p["r"], p["b"]
        return frac(F(comb(r, 2) + comb(b, 2), comb(r + b, 2)))

    def c(p, n, rng):
        r = p["r"]
        return mc(lambda g, m: (_hand(g, m, r + p["b"], 2) < r).sum(1) != 1, n, rng)

    return k, c


@key("ch2-urn-with-replacement")
def _():
    def k(p):  # at least 2 red in 3 draws with replacement
        q = F(p["r"], p["r"] + p["b"])
        return frac(3 * q**2 * (1 - q) + q**3)

    def c(p, n, rng):
        tot = p["r"] + p["b"]
        return mc(lambda g, m: (g.integers(0, tot, (m, 3)) < p["r"]).sum(1) >= 2, n, rng)

    return k, c


@key("ch2-exactly-two")
def _():
    def k(p):
        a, b, c_ = (F(x) for x in p["probs"])
        return frac(a * b * (1 - c_) + a * (1 - b) * c_ + (1 - a) * b * c_)

    def c(p, n, rng):
        pr = np.array([float(F(x)) for x in p["probs"]])
        return mc(lambda g, m: (g.random((m, 3)) < pr).sum(1) == 2, n, rng)

    return k, c


@key("ch2-independence")
def _():
    def k(p):
        return "true" if F(p["pab"]) == F(p["pa"]) * F(p["pb"]) else "false"

    def c(p, n, rng):  # exact re-check through P(A|B) = P(A)
        return Check("exact", float(F(p["pab"]) / F(p["pb"]) == F(p["pa"])))

    return k, c


@key("ch2-cond-table")
def _():
    def k(p):  # table[row][col] counts; P(row i | col j)
        t, i, j = p["table"], p["i"], p["j"]
        return frac(F(t[i][j], sum(row[j] for row in t)))

    def c(p, n, rng):
        t = np.array(p["table"])
        flat = t.ravel() / t.sum()
        i, j = p["i"], p["j"]

        def s(g, m):
            cells = g.choice(flat.size, m, p=flat)
            rows, cols = np.divmod(cells, t.shape[1])
            return np.where(cols == j, rows == i, np.nan)

        # conditional frequency: mean over draws where the condition holds
        v = np.concatenate([s(rng, 200_000) for _ in range(max(1, n // 200_000))])
        v = v[~np.isnan(v)]
        return Check("mc", v.mean(), (v.var() / len(v)) ** 0.5)

    return k, c


@key("ch2-total-prob")
def _():
    def k(p):
        return frac(sum(F(s) * F(d) for s, d in zip(p["shares"], p["defects"], strict=True)))

    def c(p, n, rng):
        sh = np.array([float(F(x)) for x in p["shares"]])
        de = np.array([float(F(x)) for x in p["defects"]])
        return mc(lambda g, m: g.random(m) < de[g.choice(len(sh), m, p=sh)], n, rng)

    return k, c


@key("ch2-bayes-test")
def _():
    def k(p):
        prev, se, sp_ = F(p["prev"]), F(p["sens"]), F(p["spec"])
        pos = prev * se + (1 - prev) * (1 - sp_)
        return frac(prev * se / pos)

    def c(p, n, rng):
        prev, se, sp_ = (float(F(p[x])) for x in ("prev", "sens", "spec"))
        sick = rng.random(n) < prev
        pos = np.where(sick, rng.random(n) < se, rng.random(n) < 1 - sp_)
        v = sick[pos].astype(float)
        return Check("mc", v.mean(), (v.var() / len(v)) ** 0.5)

    return k, c


@key("ch2-tree-draws")
def _():
    def k(p):  # P(first red | second red), two draws without replacement
        r, b = p["r"], p["b"]
        return frac(F(r - 1, r + b - 1))

    def c(p, n, rng):
        h = _hand(rng, n, p["r"] + p["b"], 2) < p["r"]
        v = h[h[:, 1], 0].astype(float)
        return Check("mc", v.mean(), (v.var() / len(v)) ** 0.5)

    return k, c
