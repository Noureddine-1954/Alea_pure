"""Monte Carlo simulation of an event, a discrete variable or a named law (all chapters)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import sympy as sp

from alea.engine.discrete import DiscreteRV
from alea.engine.spaces import Event
from alea.engine.steps import EngineError, Result, step

MAX_N = 10**6


@dataclass
class Simulation:
    n: int
    seed: int
    exact: sp.Expr | None
    checkpoints: list[int]
    running: list[float]  # running frequency (or mean) at each checkpoint
    label: str = ""


def _check(n: int, seed: int) -> None:
    if not isinstance(n, int) or not 1 <= n <= MAX_N:
        raise EngineError(f"n must be an integer in 1..{MAX_N}, got {n!r}")
    if not isinstance(seed, int):
        raise EngineError("seed must be an integer")


def _finish(hits: np.ndarray, n: int, seed: int, exact, label: str) -> Result:
    cum = np.cumsum(hits) / np.arange(1, n + 1)
    cps = sorted(set(np.unique(np.geomspace(1, n, 200).astype(int)).tolist() + [n]))
    sim = Simulation(n, seed, exact, cps, [float(cum[c - 1]) for c in cps], label)
    f = float(cum[-1])
    s = step("sim", n=n, seed=seed, f=f"{f:.6g}", v=exact if exact is not None else "?")
    return Result(
        sp.Float(f),
        [s],
        obj=sim,
        extra={
            "exact_value": exact,
            "abs_error": abs(f - float(exact)) if exact is not None else None,
        },
    )


def simulate_event(ev: Event, n: int, seed: int = 0) -> Result:
    _check(n, seed)
    rng = np.random.default_rng(seed)
    sp_ = ev.space
    p = None if sp_.weights is None else np.array([float(w) for w in sp_.weights])
    draws = rng.choice(len(sp_), size=n, p=p)
    member = np.zeros(len(sp_), dtype=bool)
    member[list(ev.idx)] = True
    return _finish(member[draws].astype(float), n, seed, sp_.prob(ev.idx), f"P({ev.name})")


def simulate_rv(rv: DiscreteRV, n: int, seed: int = 0) -> Result:
    """Running empirical mean of X next to E(X)."""
    _check(n, seed)
    rng = np.random.default_rng(seed)
    vals, probs = zip(*rv.items(), strict=True)
    draws = rng.choice(
        np.array([float(v) for v in vals]), size=n, p=np.array([float(p) for p in probs])
    )
    exact = sp.nsimplify(sum(v * p for v, p in rv.items()))
    return _finish(draws, n, seed, exact, f"E({rv.name})")


SAMPLERS = {
    "bernoulli": lambda r, p, n: r.binomial(1, float(p["p"]), n),
    "binomial": lambda r, p, n: r.binomial(int(p["n"]), float(sp.Rational(p["p"])), n),
    "geometric": lambda r, p, n: r.geometric(float(sp.Rational(p["p"])), n),
    "poisson": lambda r, p, n: r.poisson(float(sp.Rational(p["lam"])), n),
    "hypergeometric": lambda r, p, n: r.hypergeometric(
        int(p["M"]), int(p["N"]) - int(p["M"]), int(p["n"]), n
    ),
    "uniform_discrete": lambda r, p, n: r.integers(
        int(p.get("a", 1)), int(p.get("b", p.get("n", 1))) + 1, n
    ),
    "uniform": lambda r, p, n: r.uniform(float(sp.Rational(p["a"])), float(sp.Rational(p["b"])), n),
    "exponential": lambda r, p, n: r.exponential(1 / float(sp.Rational(p["lam"])), n),
    "normal": lambda r, p, n: r.normal(
        float(sp.Rational(p["mu"])), float(sp.Rational(p["sigma"])), n
    ),
}


def simulate_law(law: str, params: dict, op: str, a, n: int, seed: int = 0, b=None) -> Result:
    """Empirical frequency of {X op a} for a named law, next to the exact probability."""
    _check(n, seed)
    if law not in SAMPLERS:
        raise EngineError(f"cannot simulate law {law!r}; supported: {sorted(SAMPLERS)}")
    from alea.engine.laws_continuous import law_prob_continuous
    from alea.engine.laws_discrete import law_prob

    discrete = law not in ("uniform", "exponential", "normal")
    exact = (
        law_prob(law, params, op, a, b) if discrete else law_prob_continuous(law, params, op, a, b)
    ).value
    rng = np.random.default_rng(seed)
    xs = SAMPLERS[law](
        rng, {k: str(v) if not isinstance(v, int) else v for k, v in params.items()}, n
    )
    A = float(sp.Rational(str(a)))
    hits = {
        "=": xs == A,
        "<=": xs <= A,
        "<": xs < A,
        ">=": xs >= A,
        ">": xs > A,
        "between": (xs >= A) & (xs <= (float(sp.Rational(str(b))) if b is not None else A)),
    }.get(op)
    if hits is None:
        raise EngineError(f"unknown query {op!r}")
    return _finish(hits.astype(float), n, seed, exact, f"P(X {op} {a})")
