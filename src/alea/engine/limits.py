"""Limit theorems and bounds (chapter 6): normal approximation, Chebyshev."""

from __future__ import annotations

import sympy as sp

from alea.engine.laws_continuous import Phi
from alea.engine.steps import EngineError, Result, step, to_sympy


def normal_approx(
    law: str, params: dict, op: str, k, k2=None, continuity_correction: bool = True
) -> Result:
    """Approximate P(X op k) for X ~ binomial(n, p) or poisson(lam) by a normal law."""
    if law == "binomial":
        n, p = to_sympy(params.get("n")), to_sympy(params.get("p"))
        if not (n.is_integer and n >= 1 and 0 <= p <= 1):
            raise EngineError("binomial needs an integer n >= 1 and p in [0, 1]")
        mu, var, label = n * p, n * p * (1 - p), f"B({n}, {sp.sstr(p)})"
        ok = mu >= 5 and n * (1 - p) >= 5
    elif law == "poisson":
        lam = to_sympy(params.get("lam"))
        if not lam > 0:
            raise EngineError("poisson needs lam > 0")
        mu, var, label = lam, lam, f"P({sp.sstr(lam)})"
        ok = lam > 15
    else:
        raise EngineError(f"normal_approx supports binomial and poisson, got {law!r}")
    if var == 0:
        raise EngineError("variance is 0: no normal approximation")
    k = to_sympy(k)
    h = sp.Rational(1, 2) if continuity_correction else 0
    if op in ("<=", "<"):
        hi = k + h if op == "<=" else k - h
        lo, orig, new = -sp.oo, f"X {op} {k}", f"Y ≤ {sp.sstr(hi)}"
    elif op in (">=", ">"):
        lo = k - h if op == ">=" else k + h
        hi, orig, new = sp.oo, f"X {op} {k}", f"Y ≥ {sp.sstr(lo)}"
    elif op == "=":
        lo, hi, orig, new = k - h, k + h, f"X = {k}", f"{sp.sstr(k - h)} ≤ Y ≤ {sp.sstr(k + h)}"
        if not continuity_correction:
            raise EngineError("P(X = k) needs continuity_correction = true")
    elif op == "between":
        k2 = to_sympy(k2)
        lo, hi, orig = k - h, k2 + h, f"{k} ≤ X ≤ {k2}"
        new = f"{sp.sstr(lo)} ≤ Y ≤ {sp.sstr(hi)}"
    else:
        raise EngineError(f"unknown query {op!r}, expected <=, <, >=, >, =, between")
    s = sp.sqrt(var)

    def F(t):
        return (
            sp.Integer(0) if t == -sp.oo else (sp.Integer(1) if t == sp.oo else Phi((t - mu) / s))
        )  # noqa: E731

    v = sp.simplify(F(hi) - F(lo))
    steps = [step("napprox", law=label, mu=mu, var=var)]
    if continuity_correction:
        steps.append(step("cc", orig=orig, new=new))
    return Result(
        v, steps, warnings=[] if ok else [step("napprox_warn")], extra={"mu": mu, "variance": var}
    )


def chebyshev_bound(mean, variance, eps=None, k=None) -> Result:
    m, var = to_sympy(mean), to_sympy(variance)
    if var < 0:
        raise EngineError(f"variance must be >= 0, got {sp.sstr(var)}")
    if (eps is None) == (k is None):
        raise EngineError("give exactly one of eps (distance) or k (number of standard deviations)")
    e = to_sympy(eps) if eps is not None else to_sympy(k) * sp.sqrt(var)
    if not e > 0:
        raise EngineError(f"eps must be > 0, got {sp.sstr(e)}")
    v = sp.Min(sp.Integer(1), sp.simplify(var / e**2))
    return Result(v, [step("cheb", m=m, eps=e, var=var, v=v)])
