"""Named discrete laws (chapter 5): Bernoulli, binomial, geometric, hypergeometric, Poisson, uniform."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import sympy as sp

from alea.engine.discrete import DiscreteRV
from alea.engine.steps import EngineError, Result, step, to_sympy

oo = sp.oo


@dataclass
class Law:
    name: str
    label: str  # e.g. B(10, 1/4)
    pmf: Callable[[int], sp.Expr]
    lo: int
    hi: int | sp.Expr  # oo for infinite support
    mean: sp.Expr
    var: sp.Expr
    formula: str
    cdf: Callable[[int], sp.Expr] | None = None  # closed form P(X <= k) if any

    def to_rv(self, name: str = "X") -> DiscreteRV:
        if self.hi == oo:
            raise EngineError(f"{self.label} has infinite support; use law_prob instead of a table")
        return DiscreteRV(
            {sp.Integer(k): self.pmf(k) for k in range(self.lo, int(self.hi) + 1)}, name
        )


def _prob(name, v) -> sp.Expr:
    p = to_sympy(v)
    if not (0 <= p <= 1):
        raise EngineError(f"{name} = {sp.sstr(p)} must be in [0, 1]")
    return p


def _int(name, v, lo=0) -> int:
    x = to_sympy(v)
    if not x.is_integer or x < lo:
        raise EngineError(f"{name} must be an integer >= {lo}, got {v!r}")
    return int(x)


def _need(params: dict, *keys: str) -> list:
    missing = [k for k in keys if k not in params]
    if missing:
        raise EngineError(f"missing parameter(s) {missing}; expected {list(keys)}")
    return [params[k] for k in keys]


def make_law(law: str, params: dict) -> Law:
    if law == "bernoulli":
        (p,) = _need(params, "p")
        p = _prob("p", p)
        return Law(
            law,
            f"Ber({sp.sstr(p)})",
            lambda k: p if k == 1 else 1 - p,
            0,
            1,
            p,
            p * (1 - p),
            "P(X=1)=p, P(X=0)=1-p",
        )
    if law == "binomial":
        n, p = _need(params, "n", "p")
        n, p = _int("n", n, 1), _prob("p", p)
        return Law(
            law,
            f"B({n}, {sp.sstr(p)})",
            lambda k: sp.binomial(n, k) * p**k * (1 - p) ** (n - k),
            0,
            n,
            n * p,
            n * p * (1 - p),
            "P(X=k) = C(n,k) p^k (1-p)^(n-k)",
        )
    if law == "geometric":
        (p,) = _need(params, "p")
        p = _prob("p", p)
        if p == 0:
            raise EngineError("p must be > 0 for the geometric law")
        return Law(
            law,
            f"G({sp.sstr(p)})",
            lambda k: p * (1 - p) ** (k - 1),
            1,
            oo,
            1 / p,
            (1 - p) / p**2,
            "P(X=k) = p(1-p)^(k-1), k >= 1",
            cdf=lambda k: 1 - (1 - p) ** k,
        )
    if law == "hypergeometric":
        N, n, M = _need(params, "N", "n", "M")
        N, n, M = _int("N", N, 1), _int("n", n, 1), _int("M", M, 0)
        if n > N or M > N:
            raise EngineError(f"need n <= N and M <= N, got N = {N}, n = {n}, M = {M}")
        q = sp.Rational(M, N)
        return Law(
            law,
            f"H({N}, {n}, {M})",
            lambda k: sp.binomial(M, k) * sp.binomial(N - M, n - k) / sp.binomial(N, n),
            max(0, n - (N - M)),
            min(n, M),
            n * q,
            n * q * (1 - q) * sp.Rational(N - n, N - 1) if N > 1 else 0,
            "P(X=k) = C(M,k) C(N-M,n-k) / C(N,n)",
        )
    if law == "poisson":
        (lam,) = _need(params, "lam")
        lam = to_sympy(lam)
        if not lam > 0:
            raise EngineError(f"lam must be > 0, got {sp.sstr(lam)}")
        return Law(
            law,
            f"P({sp.sstr(lam)})",
            lambda k: lam**k * sp.exp(-lam) / sp.factorial(k),
            0,
            oo,
            lam,
            lam,
            "P(X=k) = e^(-λ) λ^k / k!",
        )
    if law == "uniform_discrete":
        if "n" in params and "a" not in params:
            a, b = 1, _int("n", params["n"], 1)
        else:
            a, b = (
                _int(k, v, -(10**9))
                for k, v in zip(("a", "b"), _need(params, "a", "b"), strict=True)
            )
        if a > b:
            raise EngineError(f"need a <= b, got a = {a}, b = {b}")
        m = b - a + 1
        return Law(
            law,
            f"U{{{a},…,{b}}}",
            lambda k: sp.Rational(1, m),
            a,
            b,
            sp.Rational(a + b, 2),
            sp.Rational(m**2 - 1, 12),
            "P(X=k) = 1/n",
        )
    raise EngineError(
        f"unknown law {law!r}; expected bernoulli, binomial, geometric, hypergeometric, poisson, uniform_discrete"
    )


def _sum(L: Law, a: int, b: int) -> sp.Expr:
    a, b = max(a, L.lo), b if L.hi == oo else min(b, int(L.hi))
    if a > b:
        return sp.Integer(0)
    if L.cdf is not None:
        return sp.simplify(L.cdf(b) - (L.cdf(a - 1) if a - 1 >= L.lo else 0))
    if b - a > 100000:
        raise EngineError("range too large to sum exactly")
    return (
        sp.nsimplify(sp.Add(*[L.pmf(k) for k in range(a, b + 1)]))
        if L.name != "poisson"
        else sp.Add(*[L.pmf(k) for k in range(a, b + 1)])
    )


def law_prob(law: str, params: dict, op: str = "=", k=0, k2=None) -> Result:
    L = make_law(law, params)
    steps = [step("law", X="X", law=L.label), step("formula", f=L.formula)]
    k = to_sympy(k)
    if not k.is_integer:
        # P(X <= 2.5) = P(X <= 2) etc.
        k = sp.floor(k) if op in ("<=", "<") else sp.ceiling(k)
        if op == "<":
            op = "<="
        if op == ">":
            op = ">="
        if op == "=":
            return Result(sp.Integer(0), steps)
    k = int(k)
    if op == "=":
        v = L.pmf(k) if L.lo <= k and (L.hi == oo or k <= L.hi) else sp.Integer(0)
        q = f"= {k}"
    elif op in ("<=", "<"):
        hi = k if op == "<=" else k - 1
        v, q = _sum(L, L.lo, hi), f"{op} {k}"
    elif op in (">=", ">"):
        lo = k if op == ">=" else k + 1
        if L.hi == oo:
            steps.append(step("complement", X="X", q=f"{op} {k}", cq=f"≤ {lo - 1}"))
            v = sp.simplify(1 - _sum(L, L.lo, lo - 1))
        else:
            v = _sum(L, lo, int(L.hi))
        q = f"{op} {k}"
    elif op == "between":
        if k2 is None:
            raise EngineError("'between' needs k and k2")
        k2 = int(to_sympy(k2))
        if k > k2:
            raise EngineError(f"need k <= k2, got {k} > {k2}")
        v, q = _sum(L, k, k2), f"∈ [{k}, {k2}]"
    else:
        raise EngineError(f"unknown query {op!r}, expected =, <=, >=, <, >, between")
    v = sp.simplify(v)
    steps.append(step("lawq", X="X", q=q, expr=sp.sstr(v), v=v))
    return Result(v, steps)


def law_moments(law: str, params: dict) -> Result:
    L = make_law(law, params)
    mean, var = sp.simplify(L.mean), sp.simplify(L.var)
    return Result(
        mean,
        [step("law", X="X", law=L.label), step("lawmom", X="X", e=mean, v=var)],
        extra={"mean": mean, "variance": var},
    )


def poisson_approx_binomial(n: int, p, k: int, op: str = "=") -> Result:
    n, p = _int("n", n, 1), _prob("p", p)
    lam = n * p
    exact_ = law_prob("binomial", {"n": n, "p": p}, op, k)
    approx = law_prob("poisson", {"lam": lam}, op, k)
    warn = [] if (n > 30 and p <= sp.Rational(1, 10) and lam < 15) else [step("poisson_warn")]
    steps = [step("poisson_approx", n=n, p=p, lam=lam)] + approx.steps[2:]
    return Result(
        approx.value, steps, warnings=warn, extra={"binomial_exact": exact_.value, "lam": lam}
    )
