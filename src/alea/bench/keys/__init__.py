"""Independent answer keys and checks. Must never import alea.engine (checked by a test).

Each family id maps to (key, check):
- key(params) -> answer value string (exact when possible: '8/9', '1 - exp(-2)', '0.6915').
- check(params, n, rng) -> Check, or {value: Check} for distributions: brute force, quadrature or
  Monte Carlo, written separately from the key.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

import numpy as np
import sympy as sp

KEYS: dict[str, tuple[Callable, Callable]] = {}


@dataclass
class Check:
    kind: str  # exact | mc | bound
    estimate: float
    se: float = 0.0


def key(fid: str):
    def deco(pair_fn):
        KEYS[fid] = pair_fn()
        return pair_fn

    return deco


def frac(x) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def num(value: str) -> float:
    return float(sp.N(sp.sympify(value), 15))


def mc(sampler: Callable, n: int, rng: np.random.Generator, chunk: int = 200_000) -> Check:
    """Monte Carlo mean of sampler(rng, m) over n draws, in chunks to bound memory."""
    s = s2 = 0.0
    done = 0
    while done < n:
        m = min(chunk, n - done)
        v = np.asarray(sampler(rng, m), dtype=float)
        s += v.sum()
        s2 += (v * v).sum()
        done += m
    mean = s / n
    var = max(s2 / n - mean * mean, 0.0)
    return Check("mc", mean, (var / n) ** 0.5)


def exact(value) -> Check:
    return Check("exact", float(value))


def agrees(value: str, c: Check, sds: float = 4.0, atol: float = 1e-9) -> bool:
    v = num(value)
    if c.kind == "exact":
        return abs(v - c.estimate) <= atol * max(1.0, abs(v))
    if c.kind == "bound":  # the key is an upper bound: the simulated probability must not exceed it
        return c.estimate <= v + sds * c.se + atol
    return abs(v - c.estimate) <= sds * c.se + atol


def load_all() -> None:
    from alea.bench.keys import ch1, ch2, ch4, ch5, ch6  # noqa: F401
