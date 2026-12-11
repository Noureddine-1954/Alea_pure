"""Chapter 5 keys: closed forms of the usual laws; checks by numpy samplers."""

from fractions import Fraction as F
from math import comb

import sympy as sp

from alea.bench.keys import Check, frac, key, mc

OPS = {"=": lambda a, b: a == b, ">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b}


def _binom_pmf(n, p, k):
    return comb(n, k) * p**k * (1 - p) ** (n - k)


@key("ch5-binom-atleast")
def _():
    def k(p):  # QCM: n questions, m choices, at least r correct
        q = F(1, p["m"])
        return frac(sum(_binom_pmf(p["n"], q, i) for i in range(p["r"], p["n"] + 1)))

    def c(p, n, rng):
        return mc(lambda g, m: g.binomial(p["n"], 1 / p["m"], m) >= p["r"], n, rng)

    return k, c


@key("ch5-binom-exact")
def _():
    def k(p):
        return frac(_binom_pmf(p["n"], F(p["p"]), p["k"]))

    def c(p, n, rng):
        return mc(lambda g, m: g.binomial(p["n"], float(F(p["p"])), m) == p["k"], n, rng)

    return k, c


@key("ch5-atleast-one")
def _():
    def k(p):
        return frac(1 - (1 - F(p["p"])) ** p["n"])

    def c(p, n, rng):
        return mc(lambda g, m: (g.random((m, p["n"])) < float(F(p["p"]))).any(1), n, rng)

    return k, c


@key("ch5-poisson")
def _():
    def k(p):  # P(X <= k) or P(X = k), X ~ P(lam), exact with exp
        lam = sp.Rational(p["lam"])
        ks = range(p["k"] + 1) if p["op"] == "<=" else [p["k"]]
        return sp.sstr(sp.simplify(sum(sp.exp(-lam) * lam**i / sp.factorial(i) for i in ks)))

    def c(p, n, rng):
        return mc(lambda g, m: OPS[p["op"]](g.poisson(float(F(p["lam"])), m), p["k"]), n, rng)

    return k, c


@key("ch5-poisson-approx")
def _():
    def k(p):  # Poisson(np) value for P(X = k)
        lam = sp.Rational(p["n"]) * sp.Rational(p["p"])
        return sp.sstr(sp.exp(-lam) * lam ** p["k"] / sp.factorial(p["k"]))

    def c(p, n, rng):
        return mc(lambda g, m: g.poisson(p["n"] * float(F(p["p"])), m) == p["k"], n, rng)

    return k, c


@key("ch5-geometric")
def _():
    def k(p):  # first success at trial k, or more than k trials needed
        q = F(p["p"])
        return frac((1 - q) ** (p["k"] - 1) * q if p["q"] == "=" else (1 - q) ** p["k"])

    def c(p, n, rng):
        x = lambda g, m: g.geometric(float(F(p["p"])), m)  # noqa: E731
        return mc(
            (lambda g, m: x(g, m) == p["k"]) if p["q"] == "=" else (lambda g, m: x(g, m) > p["k"]),
            n,
            rng,
        )

    return k, c


@key("ch5-hypergeometric")
def _():
    def k(p):  # lot of N items, M defective, sample n without replacement, exactly k defective
        return frac(
            F(comb(p["M"], p["k"]) * comb(p["N"] - p["M"], p["n"] - p["k"]), comb(p["N"], p["n"]))
        )

    def c(p, n, rng):
        return mc(
            lambda g, m: g.hypergeometric(p["M"], p["N"] - p["M"], p["n"], m) == p["k"], n, rng
        )

    return k, c


@key("ch5-with-replacement")
def _():
    def k(p):  # same lot, sample with replacement: binomial
        return frac(_binom_pmf(p["n"], F(p["M"], p["N"]), p["k"]))

    def c(p, n, rng):
        return mc(
            lambda g, m: (g.integers(0, p["N"], (m, p["n"])) < p["M"]).sum(1) == p["k"], n, rng
        )

    return k, c


@key("ch5-binom-variance")
def _():
    def k(p):
        q = F(p["p"])
        return frac(p["n"] * q * (1 - q))

    def c(p, n, rng):
        x = rng.binomial(p["n"], float(F(p["p"])), n).astype(float)
        m2 = x.var()
        return Check("mc", m2, ((((x - x.mean()) ** 4).mean() - m2 * m2) / n) ** 0.5)

    return k, c


@key("ch5-uniform-discrete")
def _():
    def k(p):  # X uniform on {1..n}: V(X)
        return frac(F(p["n"] ** 2 - 1, 12))

    def c(p, n, rng):
        x = rng.integers(1, p["n"] + 1, n).astype(float)
        m2 = x.var()
        return Check("mc", m2, ((((x - x.mean()) ** 4).mean() - m2 * m2) / n) ** 0.5)

    return k, c


@key("ch5-poisson-mean")
def _():
    def k(p):  # E(X^2) for X ~ P(lam) = lam + lam^2
        lam = F(p["lam"])
        return frac(lam + lam * lam)

    def c(p, n, rng):
        return mc(lambda g, m: g.poisson(float(F(p["lam"])), m).astype(float) ** 2, n, rng)

    return k, c
