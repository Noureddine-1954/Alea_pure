"""Chapter 6 keys: sympy integrals and erf closed forms; checks by sampling or quadrature."""

from fractions import Fraction as F
from math import erf, sqrt

import numpy as np
import sympy as sp

from alea.bench.keys import Check, frac, key, mc

x = sp.Symbol("x", positive=True)


def Phi(z: float) -> float:
    return 0.5 * (1 + erf(z / sqrt(2)))


def _power(p, rng, m):
    """X with density c x^k on [0, a]: inverse transform X = a U^(1/(k+1))."""
    return p["a"] * rng.random(m) ** (1 / (p["k"] + 1))


@key("ch6-density-constant")
def _():
    def k(p):  # f(x) = c x^k on [0, a]
        return sp.sstr(1 / sp.integrate(x ** p["k"], (x, 0, p["a"])))

    def c(p, n, rng):  # trapezoid quadrature: c = 1 / integral
        g = np.linspace(0, p["a"], 200_001)
        return Check("exact", 1 / np.trapezoid(g ** p["k"], g))

    return k, c


@key("ch6-density-prob")
def _():
    def k(p):
        cst = 1 / sp.integrate(x ** p["k"], (x, 0, p["a"]))
        return sp.sstr(sp.integrate(cst * x ** p["k"], (x, 0, sp.Rational(p["b"]))))

    def c(p, n, rng):
        return mc(lambda g, m: _power(p, g, m) <= float(F(p["b"])), n, rng)

    return k, c


@key("ch6-density-expectation")
def _():
    def k(p):
        cst = 1 / sp.integrate(x ** p["k"], (x, 0, p["a"]))
        return sp.sstr(sp.integrate(cst * x ** (p["k"] + 1), (x, 0, p["a"])))

    def c(p, n, rng):
        return mc(lambda g, m: _power(p, g, m), n, rng)

    return k, c


@key("ch6-density-median")
def _():
    def k(p):  # F(m) = (m/a)^(k+1) = 1/2
        return sp.sstr(sp.nsimplify(p["a"]) * sp.Rational(1, 2) ** sp.Rational(1, p["k"] + 1))

    def c(p, n, rng):
        s = _power(p, rng, n)
        med = float(np.median(s))
        f = (p["k"] + 1) * med ** p["k"] / p["a"] ** (p["k"] + 1)
        return Check("mc", med, 1 / (2 * f * sqrt(n)))

    return k, c


@key("ch6-exp-memoryless")
def _():
    def k(p):
        return sp.sstr(sp.exp(-sp.Rational(p["lam"]) * sp.Rational(p["t"])))

    def c(p, n, rng):
        lam = float(F(p["lam"]))
        s, t = float(F(p["s"])), float(F(p["t"]))
        v = rng.exponential(1 / lam, n)
        v = v[v > s]
        hit = (v > s + t).astype(float)
        return Check("mc", hit.mean(), (hit.var() / len(hit)) ** 0.5)

    return k, c


@key("ch6-exp-interval")
def _():
    def k(p):
        lam, a, b = (sp.Rational(p[q]) for q in ("lam", "a", "b"))
        return sp.sstr(sp.exp(-lam * a) - sp.exp(-lam * b))

    def c(p, n, rng):
        lam, a, b = (float(F(p[q])) for q in ("lam", "a", "b"))
        return mc(lambda g, m: ((v := g.exponential(1 / lam, m)) >= a) & (v <= b), n, rng)

    return k, c


def _table(z: float) -> float:
    """Course table reading: z rounded to 2 decimals, Phi to 4 decimals, Phi(-z) = 1 - Phi(z)."""
    z = round(z, 2)
    return round(Phi(abs(z)), 4) if z >= 0 else round(1 - round(Phi(-z), 4), 4)


@key("ch6-normal-table")
def _():
    def k(p):  # P(X <= x), X ~ N(mu, sigma^2)
        return f"{_table((p['x'] - p['mu']) / p['sigma']):.4f}"

    def c(p, n, rng):
        return mc(lambda g, m: g.normal(p["mu"], p["sigma"], m) <= p["x"], n, rng)

    return k, c


@key("ch6-normal-interval")
def _():
    def k(p):
        return f"{_table((p['b'] - p['mu']) / p['sigma']) - _table((p['a'] - p['mu']) / p['sigma']):.4f}"

    def c(p, n, rng):
        return mc(
            lambda g, m: ((v := g.normal(p["mu"], p["sigma"], m)) >= p["a"]) & (v <= p["b"]), n, rng
        )

    return k, c


@key("ch6-normal-sum")
def _():
    def k(p):  # X + Y ~ N(m1 + m2, s1^2 + s2^2)
        s = sqrt(p["s1"] ** 2 + p["s2"] ** 2)
        return f"{_table((p['c'] - p['m1'] - p['m2']) / s):.4f}"

    def c(p, n, rng):
        return mc(
            lambda g, m: g.normal(p["m1"], p["s1"], m) + g.normal(p["m2"], p["s2"], m) <= p["c"],
            n,
            rng,
        )

    return k, c


@key("ch6-normal-approx-binom")
def _():
    def k(p):  # P(X <= k) with continuity correction, X ~ B(n, p) ~ N(np, np(1-p))
        q = float(F(p["p"]))
        mu, sd = p["n"] * q, sqrt(p["n"] * q * (1 - q))
        return f"{_table((p['k'] + 0.5 - mu) / sd):.4f}"

    def c(p, n, rng):
        q = float(F(p["p"]))
        return mc(
            lambda g, m: g.normal(p["n"] * q, sqrt(p["n"] * q * (1 - q)), m) <= p["k"] + 0.5, n, rng
        )

    return k, c


@key("ch6-chebyshev")
def _():
    def k(p):
        return frac(min(F(1), F(p["var"]) / F(p["eps"]) ** 2))

    def c(p, n, rng):  # any law with this variance must respect the bound: try a normal one
        return Check("bound", *_freq(rng, n, p))

    return k, c


def _freq(rng, n, p):
    v = np.abs(rng.normal(0, sqrt(float(F(p["var"]))), n)) >= float(F(p["eps"]))
    return v.mean(), (v.var() / n) ** 0.5


@key("ch6-uniform")
def _():
    def k(p):
        a, b, c_, d = (F(p[q]) for q in ("a", "b", "c", "d"))
        return frac((min(d, b) - max(c_, a)) / (b - a))

    def c(p, n, rng):
        return mc(
            lambda g, m: ((v := g.uniform(p["a"], p["b"], m)) >= p["c"]) & (v <= p["d"]), n, rng
        )

    return k, c


@key("ch6-var-combination")
def _():
    def k(p):  # V(aX + bY) = a^2 V(X) + b^2 V(Y) + 2ab Cov(X, Y)
        a, b = p["a"], p["b"]
        return frac(a * a * F(p["vx"]) + b * b * F(p["vy"]) + 2 * a * b * F(p["cov"]))

    def c(p, n, rng):
        cov = np.array([[p["vx"], p["cov"]], [p["cov"], p["vy"]]], dtype=float)
        z = rng.multivariate_normal([0, 0], cov, n) @ np.array([p["a"], p["b"]], dtype=float)
        m2 = z.var()
        return Check("mc", m2, ((((z - z.mean()) ** 4).mean() - m2 * m2) / n) ** 0.5)

    return k, c
