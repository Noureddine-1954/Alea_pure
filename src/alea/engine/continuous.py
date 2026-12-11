"""Continuous random variables given by a density (chapter 6)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import sympy as sp

from alea.engine import expr as E
from alea.engine.steps import EngineError, Result, step, to_sympy

x = E.symbol("x")


@dataclass
class ContinuousRV:
    pieces: list[tuple[sp.Expr, sp.Expr, sp.Expr]]  # (f(x), a, b), f = 0 elsewhere
    name: str = "X"

    def density(self) -> sp.Expr:
        return sp.Piecewise(*[(f, (x >= a) & (x <= b)) for f, a, b in self.pieces], (0, True))

    def integral(self, g: sp.Expr, lo=-sp.oo, hi=sp.oo) -> sp.Expr:
        tot = sp.Integer(0)
        for f, a, b in self.pieces:
            u, v = sp.Max(a, lo), sp.Min(b, hi)
            if bool(u < v):
                tot += sp.integrate(g * f, (x, u, v))
        return sp.simplify(tot)

    @property
    def lo(self):
        return min(a for _, a, _ in self.pieces)

    @property
    def hi(self):
        return max(b for _, _, b in self.pieces)


def _bound(v) -> sp.Expr:
    if isinstance(v, str) and v.strip() in ("-oo", "-inf", "-infinity"):
        return -sp.oo
    if isinstance(v, str) and v.strip() in ("oo", "inf", "+oo", "+inf", "infinity"):
        return sp.oo
    if isinstance(v, str):
        return E.parse(v, ())
    return to_sympy(v)


def _pieces(pieces: list[dict], params: tuple[str, ...] = ()) -> list[tuple]:
    if not pieces:
        raise EngineError("give at least one piece {expression, a, b}")
    out = []
    for p in pieces:
        try:
            f, a, b = p["expression"], p["a"], p["b"]
        except (KeyError, TypeError) as e:
            raise EngineError("each piece needs expression, a and b") from e
        fa, A, B = E.parse(f, ("x", *params)), _bound(a), _bound(b)
        if not bool(A < B):
            raise EngineError(f"need a < b in each piece, got [{sp.sstr(A)}, {sp.sstr(B)}]")
        out.append((fa, A, B))
    out.sort(key=lambda t: float(t[1]) if t[1].is_finite else -1e300)
    for (_, _, b1), (_, a2, _) in zip(out, out[1:], strict=False):
        if bool(a2 < b1):
            raise EngineError("pieces overlap")
    return out


def _nonneg(f: sp.Expr, a: sp.Expr, b: sp.Expr) -> bool:
    """f >= 0 on [a, b]: symbolic when sympy can decide, else a dense numeric check."""
    try:
        neg = sp.solveset(f < 0, x, sp.Interval(a, b))
        return neg.is_empty if neg.is_empty is not None else _num_nonneg(f, a, b)
    except (NotImplementedError, TypeError, ValueError):
        return _num_nonneg(f, a, b)


def _num_nonneg(f, a, b) -> bool:
    lo = float(a) if a.is_finite else -50.0
    hi = float(b) if b.is_finite else 50.0
    g = sp.lambdify(x, f, "numpy")
    xs = np.linspace(lo, hi, 2001)
    with np.errstate(all="ignore"):
        ys = np.broadcast_to(np.asarray(g(xs), dtype=float), xs.shape)
    ys = ys[np.isfinite(ys)]
    return bool((ys >= -1e-12).all())


def make_density(pieces: list[dict], name: str = "X") -> Result:
    ps = _pieces(pieces)
    for f, a, b in ps:
        if not _nonneg(f, a, b):
            raise EngineError(
                f"f = {sp.sstr(f)} takes negative values on [{sp.sstr(a)}, {sp.sstr(b)}]; a density must be >= 0"
            )
    rv = ContinuousRV(ps, name)
    tot = rv.integral(sp.Integer(1))
    if tot.has(sp.oo, sp.zoo, sp.nan) or not tot.is_finite:
        raise EngineError("the integral of f diverges; a density must integrate to 1")
    if sp.simplify(tot - 1) != 0:
        raise EngineError(f"the integral of f is {sp.sstr(tot)}, expected 1")
    return Result(tot, [step("density_ok", v=tot)], obj=rv)


def find_constant(pieces: list[dict], constant: str = "c") -> Result:
    """Solve for the constant that makes f a density, e.g. c/(1+x^2) on R gives c = 1/pi."""
    ps = _pieces(pieces, (constant,))
    c = E.symbol(constant)
    tot = sp.simplify(sum(sp.integrate(f, (x, a, b)) for f, a, b in ps))
    sols = [s for s in sp.solve(sp.Eq(tot, 1), c) if s.is_real]
    if len(sols) != 1:
        raise EngineError(f"no unique constant: ∫ f = {sp.sstr(tot)}")
    val = sp.simplify(sols[0])
    fixed = [(f.subs(c, val), a, b) for f, a, b in ps]
    for f, a, b in fixed:
        if not _nonneg(f, a, b):
            raise EngineError(
                f"with {constant} = {sp.sstr(val)}, f is negative somewhere: no valid density"
            )
    rv = ContinuousRV(fixed, "X")
    return Result(val, [step("const", integral=tot, c=constant, v=val)], obj=rv)


def prob_interval(rv: ContinuousRV, a, b) -> Result:
    A, B = _bound(a), _bound(b)
    if not bool(A <= B):
        raise EngineError(f"need a <= b, got a = {sp.sstr(A)} > b = {sp.sstr(B)}")
    v = rv.integral(sp.Integer(1), A, B)
    return Result(v, [step("interval", a=A, b=B, v=v)])


def cdf_continuous(rv: ContinuousRV, at) -> Result:
    X = _bound(at)
    v = rv.integral(sp.Integer(1), -sp.oo, X)
    return Result(v, [step("ccdf", x=X, v=v)])


def quantile(rv: ContinuousRV, p) -> Result:
    p = to_sympy(p)
    if not (0 < p < 1):
        raise EngineError(f"p must be in (0, 1), got {sp.sstr(p)}")
    q = E.symbol("q")
    acc = sp.Integer(0)
    for f, a, b in rv.pieces:
        mass = sp.integrate(f, (x, a, b))
        if bool(acc + mass >= p):
            Fq = acc + sp.integrate(f, (x, a, q))
            sols = [
                s for s in sp.solve(sp.Eq(Fq, p), q) if s.is_real and bool(a <= s) and bool(s <= b)
            ]
            if not sols:
                lo = float(a) if a.is_finite else float(b) - 50
                hi = float(b) if b.is_finite else float(a) + 50
                sols = [sp.nsolve(Fq - p, q, (lo + hi) / 2)]
            v = sp.simplify(sols[0])
            return Result(v, [step("quantile", p=p, v=v)])
        acc += mass
    raise EngineError("quantile not found")


def expectation_continuous(rv: ContinuousRV) -> Result:
    v = rv.integral(x)
    if v.has(sp.oo, sp.zoo, sp.nan, -sp.oo):
        raise EngineError("E(X) does not exist: the integral of x f(x) diverges")
    return Result(v, [step("cesp", v=v)])


def variance_continuous(rv: ContinuousRV) -> Result:
    m1 = expectation_continuous(rv).value
    m2 = rv.integral(x**2)
    if m2.has(sp.oo, sp.zoo, sp.nan):
        raise EngineError("V(X) does not exist: the integral of x² f(x) diverges")
    v = sp.simplify(m2 - m1**2)
    return Result(v, [step("cesp", v=m1), step("cvar", m2=m2, m1=m1, v=v)])
