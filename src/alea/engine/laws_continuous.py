"""Named continuous laws (chapter 6): uniform, exponential, normal, gamma, chi2, Student."""

from __future__ import annotations

from dataclasses import dataclass

import sympy as sp
from scipy import stats

from alea.engine.continuous import ContinuousRV, x
from alea.engine.steps import EngineError, Result, step, to_sympy

oo = sp.oo


def Phi(z: sp.Expr) -> sp.Expr:
    return (1 + sp.erf(z / sp.sqrt(2))) / 2


@dataclass
class CLaw:
    name: str
    label: str
    pdf: sp.Expr
    lo: sp.Expr
    hi: sp.Expr
    mean: sp.Expr
    var: sp.Expr
    scipy: object
    exact_cdf: bool

    def cdf(self, t: sp.Expr) -> sp.Expr:
        if t == -oo:
            return sp.Integer(0)
        if t == oo:
            return sp.Integer(1)
        if self.exact_cdf:
            if self.name == "normal":
                m, s = self.mean, sp.sqrt(self.var)
                return sp.simplify(Phi((t - m) / s))
            u = sp.Max(self.lo, sp.Min(t, self.hi))
            return (
                sp.simplify(sp.integrate(self.pdf, (x, self.lo, u)))
                if bool(t > self.lo)
                else sp.Integer(0)
            )
        return sp.Float(self.scipy.cdf(float(t)), 15)

    def to_rv(self) -> ContinuousRV:
        return ContinuousRV([(self.pdf, self.lo, self.hi)], "X")


def _pos(name, v) -> sp.Expr:
    t = to_sympy(v)
    if not t > 0:
        raise EngineError(f"{name} must be > 0, got {sp.sstr(t)}")
    return t


def _need(params: dict, *keys):
    missing = [k for k in keys if k not in params]
    if missing:
        raise EngineError(f"missing parameter(s) {missing}; expected {list(keys)}")
    return [params[k] for k in keys]


def make_claw(law: str, params: dict) -> CLaw:
    if law == "uniform":
        a, b = (to_sympy(v) for v in _need(params, "a", "b"))
        if not a < b:
            raise EngineError(f"need a < b, got a = {sp.sstr(a)}, b = {sp.sstr(b)}")
        return CLaw(
            law,
            f"U([{sp.sstr(a)}, {sp.sstr(b)}])",
            1 / (b - a),
            a,
            b,
            (a + b) / 2,
            (b - a) ** 2 / 12,
            stats.uniform(float(a), float(b - a)),
            True,
        )
    if law == "exponential":
        (lam,) = _need(params, "lam")
        lam = _pos("lam", lam)
        return CLaw(
            law,
            f"E({sp.sstr(lam)})",
            lam * sp.exp(-lam * x),
            sp.Integer(0),
            oo,
            1 / lam,
            1 / lam**2,
            stats.expon(scale=1 / float(lam)),
            True,
        )
    if law == "normal":
        mu, sigma = _need(params, "mu", "sigma")
        mu, sigma = to_sympy(mu), _pos("sigma (standard deviation)", sigma)
        pdf = sp.exp(-((x - mu) ** 2) / (2 * sigma**2)) / (sigma * sp.sqrt(2 * sp.pi))
        return CLaw(
            law,
            f"N({sp.sstr(mu)}, {sp.sstr(sigma**2)})",
            pdf,
            -oo,
            oo,
            mu,
            sigma**2,
            stats.norm(float(mu), float(sigma)),
            True,
        )
    if law == "gamma":
        a, lam = _need(params, "a", "lam")
        a, lam = _pos("a", a), _pos("lam", lam)
        pdf = lam**a / sp.gamma(a) * x ** (a - 1) * sp.exp(-lam * x)
        return CLaw(
            law,
            f"Γ({sp.sstr(a)}, {sp.sstr(lam)})",
            pdf,
            sp.Integer(0),
            oo,
            a / lam,
            a / lam**2,
            stats.gamma(float(a), scale=1 / float(lam)),
            a.is_integer is True,
        )
    if law == "chi2":
        (n,) = _need(params, "n")
        n = to_sympy(n)
        if not (n.is_integer and n >= 1):
            raise EngineError(f"degrees of freedom n must be an integer >= 1, got {sp.sstr(n)}")
        pdf = x ** (n / 2 - 1) * sp.exp(-x / 2) / (2 ** (n / 2) * sp.gamma(n / 2))
        return CLaw(
            law, f"χ²({n})", pdf, sp.Integer(0), oo, n, 2 * n, stats.chi2(int(n)), bool(n % 2 == 0)
        )
    if law == "student":
        (n,) = _need(params, "n")
        n = to_sympy(n)
        if not (n.is_integer and n >= 1):
            raise EngineError(f"degrees of freedom n must be an integer >= 1, got {sp.sstr(n)}")
        pdf = (
            sp.gamma((n + 1) / 2)
            / (sp.sqrt(n * sp.pi) * sp.gamma(n / 2))
            * (1 + x**2 / n) ** (-(n + 1) / 2)
        )
        mean = sp.Integer(0) if n > 1 else sp.nan
        var = n / (n - 2) if n > 2 else (oo if n == 2 else sp.nan)
        return CLaw(law, f"T({n})", pdf, -oo, oo, mean, var, stats.t(int(n)), False)
    raise EngineError(
        f"unknown law {law!r}; expected uniform, exponential, normal, gamma, chi2, student"
    )


def law_prob_continuous(law: str, params: dict, op: str = "<=", a=0, b=None) -> Result:
    L = make_claw(law, params)
    A = to_sympy(a)
    steps = [step("law", X="X", law=L.label)]
    if op in ("<=", "<"):
        v, q = L.cdf(A), f"{op} {sp.sstr(A)}"
    elif op in (">=", ">"):
        v, q = sp.simplify(1 - L.cdf(A)), f"{op} {sp.sstr(A)}"
    elif op == "between":
        if b is None:
            raise EngineError("'between' needs a and b")
        B = to_sympy(b)
        if not A <= B:
            raise EngineError(f"need a <= b, got a = {sp.sstr(A)} > b = {sp.sstr(B)}")
        v, q = sp.simplify(L.cdf(B) - L.cdf(A)), f"∈ [{sp.sstr(A)}, {sp.sstr(B)}]"
    elif op == "=":
        v, q = sp.Integer(0), f"= {sp.sstr(A)}"
    else:
        raise EngineError(f"unknown query {op!r}, expected <=, <, >=, >, between, =")
    steps.append(step("lawq", X="X", q=q, expr=sp.sstr(v), v=v))
    return Result(v, steps)


def law_quantile_continuous(law: str, params: dict, p) -> Result:
    L = make_claw(law, params)
    p = to_sympy(p)
    if not (0 < p < 1):
        raise EngineError(f"p must be in (0, 1), got {sp.sstr(p)}")
    if law == "uniform":
        v = L.lo + p * (L.hi - L.lo)
    elif law == "exponential":
        v = -sp.log(1 - p) / (1 / L.mean)
    elif law == "normal":
        v = L.mean + sp.sqrt(L.var) * sp.sqrt(2) * sp.erfinv(2 * p - 1)
    else:
        v = sp.Float(L.scipy.ppf(float(p)), 15)
    v = sp.simplify(v)
    return Result(v, [step("law", X="X", law=L.label), step("quantile", p=p, v=v)])


def law_moments_continuous(law: str, params: dict) -> Result:
    L = make_claw(law, params)
    mean, var = sp.simplify(L.mean), sp.simplify(L.var)
    return Result(
        mean,
        [step("law", X="X", law=L.label), step("lawmom", X="X", e=mean, v=var)],
        extra={"mean": mean, "variance": var},
    )


def standardize_normal(x_value, mu, sigma) -> Result:
    X, m = to_sympy(x_value), to_sympy(mu)
    s = _pos("sigma (standard deviation)", sigma)
    z = sp.nsimplify((X - m) / s)
    z_tab = round(float(z), 2)  # the course table is read at 2 decimals
    phi = round(float(Phi(sp.Rational(str(z_tab)))), 4)
    v = sp.Float(f"{phi:.4f}")
    return Result(
        v,
        [step("standardize", x=X, mu=m, sigma=s, z=z, phi=f"{phi:.4f}")],
        extra={"z": z, "phi_exact": Phi(z)},
    )


def memoryless_check(lam, s, t) -> Result:
    """P(X > s + t | X > s) for X ~ E(lam), equal to P(X > t)."""
    lam, s, t = _pos("lam", lam), to_sympy(s), to_sympy(t)
    if s < 0 or t < 0:
        raise EngineError("s and t must be >= 0")
    v = sp.simplify(sp.exp(-lam * (s + t)) / sp.exp(-lam * s))
    return Result(v, [step("memoryless")])
