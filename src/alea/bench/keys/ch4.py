"""Chapters 3-4 keys: Fraction sums over tables; checks by Monte Carlo."""

from fractions import Fraction as F
from itertools import product

import numpy as np

from alea.bench.keys import Check, frac, key, mc


def _law(p):
    return [F(v) for v in p["values"]], [F(q) for q in p["probs"]]


def _draw(p, rng, m):
    v, q = _law(p)
    return np.array([float(x) for x in v])[rng.choice(len(v), m, p=np.array([float(x) for x in q]))]


def _var_check(sampler, n, rng):
    x = sampler(rng, n)
    m2 = x.var()
    m4 = ((x - x.mean()) ** 4).mean()
    return Check("mc", m2, ((m4 - m2 * m2) / n) ** 0.5)


@key("ch4-law-max-dice")
def _():
    def k(p):  # distribution of max (or min) of two fair dice with `faces` faces
        f, n = (max if p["f"] == "max" else min), p["faces"]
        out = {}
        for a, b in product(range(1, n + 1), repeat=2):
            out[f(a, b)] = out.get(f(a, b), 0) + F(1, n * n)
        return {str(x): frac(q) for x, q in sorted(out.items())}

    def c(p, n, rng):
        f, m = (np.maximum if p["f"] == "max" else np.minimum), p["faces"]
        v = f(rng.integers(1, m + 1, n), rng.integers(1, m + 1, n))
        return {
            str(x): Check("mc", (v == x).mean(), ((v == x).var() / n) ** 0.5)
            for x in range(1, m + 1)
        }

    return k, c


@key("ch4-cdf")
def _():
    def k(p):
        v, q = _law(p)
        return frac(sum(qi for vi, qi in zip(v, q, strict=True) if vi <= F(p["x"])))

    def c(p, n, rng):
        return mc(lambda g, m: _draw(p, g, m) <= float(F(p["x"])), n, rng)

    return k, c


@key("ch4-game-expectation")
def _():
    def k(p):  # die; win `win` if face in S, else lose `bet`
        q = F(len(p["S"]), 6)
        return frac(q * p["win"] - (1 - q) * p["bet"])

    def c(p, n, rng):
        S = np.array(p["S"])
        return mc(
            lambda g, m: np.where(np.isin(g.integers(1, 7, m), S), p["win"], -p["bet"]), n, rng
        )

    return k, c


@key("ch4-game-variance")
def _():
    def k(p):
        q = F(len(p["S"]), 6)
        e = q * p["win"] - (1 - q) * p["bet"]
        e2 = q * p["win"] ** 2 + (1 - q) * p["bet"] ** 2
        return frac(e2 - e * e)

    def c(p, n, rng):
        S = np.array(p["S"])
        return _var_check(
            lambda g, m: np.where(np.isin(g.integers(1, 7, m), S), p["win"], -p["bet"]).astype(
                float
            ),
            n,
            rng,
        )

    return k, c


@key("ch4-function-expectation")
def _():
    def k(p):  # E((X - a)^2)
        v, q = _law(p)
        return frac(sum(qi * (vi - p["a"]) ** 2 for vi, qi in zip(v, q, strict=True)))

    def c(p, n, rng):
        return mc(lambda g, m: (_draw(p, g, m) - p["a"]) ** 2, n, rng)

    return k, c


@key("ch4-table-variance")
def _():
    def k(p):
        v, q = _law(p)
        e = sum(a * b for a, b in zip(v, q, strict=True))
        return frac(sum(b * (a - e) ** 2 for a, b in zip(v, q, strict=True)))

    def c(p, n, rng):
        return _var_check(lambda g, m: _draw(p, g, m), n, rng)

    return k, c


def _joint(p):
    return (
        [F(x) for x in p["xs"]],
        [F(y) for y in p["ys"]],
        [[F(c) for c in row] for row in p["table"]],
    )


def _joint_draw(p, rng, m):
    xs, ys, t = _joint(p)
    flat = np.array([float(c) for row in t for c in row])
    cells = rng.choice(flat.size, m, p=flat / flat.sum())
    i, j = np.divmod(cells, len(ys))
    return np.array([float(x) for x in xs])[i], np.array([float(y) for y in ys])[j]


@key("ch4-joint-conditional")
def _():
    def k(p):  # P(X = xs[i] | Y = ys[j])
        xs, ys, t = _joint(p)
        return frac(t[p["i"]][p["j"]] / sum(row[p["j"]] for row in t))

    def c(p, n, rng):
        x, y = _joint_draw(p, rng, n)
        sel = y == float(F(p["ys"][p["j"]]))
        v = (x[sel] == float(F(p["xs"][p["i"]]))).astype(float)
        return Check("mc", v.mean(), (v.var() / len(v)) ** 0.5)

    return k, c


@key("ch4-joint-marginal")
def _():
    def k(p):  # E(Y) from the joint table
        xs, ys, t = _joint(p)
        return frac(sum(ys[j] * t[i][j] for i in range(len(xs)) for j in range(len(ys))))

    def c(p, n, rng):
        return mc(lambda g, m: _joint_draw(p, g, m)[1], n, rng)

    return k, c


@key("ch4-covariance")
def _():
    def k(p):
        xs, ys, t = _joint(p)
        cells = [(xs[i], ys[j], t[i][j]) for i in range(len(xs)) for j in range(len(ys))]
        ex = sum(x * q for x, _, q in cells)
        ey = sum(y * q for _, y, q in cells)
        return frac(sum(x * y * q for x, y, q in cells) - ex * ey)

    def c(p, n, rng):
        x, y = _joint_draw(p, rng, n)
        d = (x - x.mean()) * (y - y.mean())
        return Check("mc", d.mean(), (d.var() / n) ** 0.5)

    return k, c


@key("ch4-sum-law")
def _():
    def k(p):  # P(X + Y = s), X and Y independent tables
        vx, qx = [F(v) for v in p["x"]["values"]], [F(q) for q in p["x"]["probs"]]
        vy, qy = [F(v) for v in p["y"]["values"]], [F(q) for q in p["y"]["probs"]]
        return frac(
            sum(
                a * b
                for xv, a in zip(vx, qx, strict=True)
                for yv, b in zip(vy, qy, strict=True)
                if xv + yv == p["s"]
            )
        )

    def c(p, n, rng):
        return mc(lambda g, m: _draw(p["x"], g, m) + _draw(p["y"], g, m) == p["s"], n, rng)

    return k, c
