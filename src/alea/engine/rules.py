"""Probability rules (chapter 2): conditional probability, total probability, Bayes, independence."""

from __future__ import annotations

import sympy as sp

from alea.engine.steps import EngineError, Result, step, to_sympy


def _p(name: str, x) -> sp.Expr:
    v = to_sympy(x)
    if not (0 <= v <= 1):
        raise EngineError(f"{name} = {sp.sstr(v)} must be in [0, 1]")
    return v


def conditional_prob(p_ab, p_b) -> Result:
    ab, b = _p("P(A∩B)", p_ab), _p("P(B)", p_b)
    if b == 0:
        raise EngineError("P(B) must be > 0 to condition on B")
    if ab > b:
        raise EngineError(f"P(A∩B) = {sp.sstr(ab)} cannot exceed P(B) = {sp.sstr(b)}")
    v = ab / b
    return Result(v, [step("cond", ab=ab, b=b, v=v)])


def _check_partition(priors, likelihoods):
    pri = [_p(f"priors[{i}]", x) for i, x in enumerate(priors)]
    lik = [_p(f"likelihoods[{i}]", x) for i, x in enumerate(likelihoods)]
    if len(pri) != len(lik) or len(pri) < 2:
        raise EngineError(
            f"need the same number (>= 2) of priors and likelihoods, got {len(pri)} and {len(lik)}"
        )
    if sum(pri) != 1:
        raise EngineError(f"priors sum to {sp.sstr(sum(pri))}, expected 1")
    return pri, lik


def total_probability(priors, likelihoods) -> Result:
    pri, lik = _check_partition(priors, likelihoods)
    v = sum(p * q for p, q in zip(pri, lik, strict=True))
    expr = " + ".join(f"{sp.sstr(q)}×{sp.sstr(p)}" for p, q in zip(pri, lik, strict=True))
    return Result(v, [step("total", expr=expr, v=v)])


def bayes(priors, likelihoods, target: int = 0) -> Result:
    pri, lik = _check_partition(priors, likelihoods)
    if not 0 <= target < len(pri):
        raise EngineError(f"target must be an index in 0..{len(pri) - 1}, got {target}")
    tot = total_probability(priors, likelihoods)
    if tot.value == 0:
        raise EngineError("P(B) = 0: the observed event is impossible, Bayes does not apply")
    num = pri[target] * lik[target]
    v = num / tot.value
    return Result(v, tot.steps + [step("bayes", i=target + 1, num=num, den=tot.value, v=v)])


def check_independence(p_a, p_b, p_ab) -> Result:
    a, b, ab = _p("P(A)", p_a), _p("P(B)", p_b), _p("P(A∩B)", p_ab)
    if ab > min(a, b):
        raise EngineError(f"P(A∩B) = {sp.sstr(ab)} cannot exceed P(A) or P(B)")
    prod = a * b
    ok = sp.simplify(prod - ab) == 0
    s = (
        step("indep_yes", pa=a, pb=b, prod=prod)
        if ok
        else step("indep_no", pa=a, pb=b, prod=prod, pab=ab)
    )
    return Result(sp.true if ok else sp.false, [s])
