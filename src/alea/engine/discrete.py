"""Discrete random variables with finite support (chapters 3-4)."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

import sympy as sp

from alea.engine import expr as E
from alea.engine.spaces import Space, _num
from alea.engine.steps import EngineError, Result, step, to_sympy


@dataclass
class DiscreteRV:
    law: dict[sp.Expr, sp.Expr]  # value -> probability, sorted by value
    name: str = "X"

    def items(self):
        return sorted(self.law.items(), key=lambda kv: float(kv[0]))

    def fmt(self) -> str:
        return "{" + ", ".join(f"{sp.sstr(x)}: {sp.sstr(p)}" for x, p in self.items()) + "}"


def _law(values, probs) -> dict[sp.Expr, sp.Expr]:
    if len(values) != len(probs):
        raise EngineError(
            f"values and probs must have the same length, got {len(values)} and {len(probs)}"
        )
    if not values:
        raise EngineError("values must not be empty")
    xs = [to_sympy(v) for v in values]
    ps = [to_sympy(p) for p in probs]
    if len(set(xs)) != len(xs):
        raise EngineError("values must be distinct")
    if any(not (0 <= p <= 1) for p in ps):
        raise EngineError("every probability must be in [0, 1]")
    tot = sp.nsimplify(sum(ps))
    if tot != 1:
        raise EngineError(f"probs sum to {sp.sstr(tot)}, expected 1")
    return dict(zip(xs, ps, strict=True))


def make_rv(values, probs, name: str = "X") -> Result:
    rv = DiscreteRV(_law(values, probs), name)
    return Result(sp.Integer(len(rv.law)), [step("rv", name=name, law=rv.fmt())], obj=rv)


def rv_from_space(space: Space, mapping: str, name: str = "X") -> Result:
    """mapping: an expression of the outcome, e.g. 'sum', 'max', 'min', 'count:P', 'x1-x2'."""
    law: dict[sp.Expr, sp.Expr] = defaultdict(lambda: sp.Integer(0))
    for i, o in enumerate(space.outcomes):
        p = space.prob(frozenset([i]))
        law[_map_outcome(mapping, o)] += p
    rv = DiscreteRV({k: v for k, v in law.items() if v != 0}, name)
    return Result(sp.Integer(len(rv.law)), [step("rv", name=name, law=rv.fmt())], obj=rv)


def _map_outcome(mapping: str, o: tuple) -> sp.Expr:
    if mapping.startswith("count:"):
        target = mapping.split(":", 1)[1]
        from alea.engine.spaces import _matches

        tgt: object = int(target) if target.lstrip("-").isdigit() else target
        return sp.Integer(sum(_matches(v, tgt) for v in o))
    nums = [_num(v) for v in o]
    if not all(isinstance(v, int | float) for v in nums):
        raise EngineError(
            f"mapping {mapping!r} needs numeric outcomes; use 'count:<value>' for labels"
        )
    if mapping in ("sum", "max", "min", "product"):
        f = {"sum": sum, "max": max, "min": min, "product": lambda v: sp.prod(v)}[mapping]
        return to_sympy(f(nums))
    variables = tuple(f"x{i + 1}" for i in range(len(nums)))
    e = E.parse(mapping, variables)
    return sp.nsimplify(e.subs({E.symbol(v): n for v, n in zip(variables, nums, strict=True)}))


def rv_from_function(rv: DiscreteRV, expression: str, name: str = "Y") -> Result:
    e = E.parse(expression, ("x",))
    x = E.symbol("x")
    law: dict[sp.Expr, sp.Expr] = defaultdict(lambda: sp.Integer(0))
    for v, p in rv.items():
        y = sp.simplify(e.subs(x, v))
        if not y.is_real:
            raise EngineError(f"{expression} is not real at x = {sp.sstr(v)}")
        law[y] += p
    out = DiscreteRV(dict(law), name)
    return Result(
        sp.Integer(len(out.law)),
        [step("fn", expr=expression), step("rv", name=name, law=out.fmt())],
        obj=out,
    )


QUERY_OPS = ("=", "<=", ">=", "<", ">", "between")


def select(rv_items, op: str, a, b=None):
    a = to_sympy(a)
    if op == "between":
        if b is None:
            raise EngineError("'between' needs a and b")
        b = to_sympy(b)
        if a > b:
            raise EngineError(f"need a <= b, got a = {sp.sstr(a)} > b = {sp.sstr(b)}")
        return [(x, p) for x, p in rv_items if a <= x <= b], f"∈ [{sp.sstr(a)}, {sp.sstr(b)}]"
    f = {"=": sp.Eq, "<=": sp.Le, ">=": sp.Ge, "<": sp.Lt, ">": sp.Gt}.get(op)
    if f is None:
        raise EngineError(f"unknown query {op!r}, expected one of {QUERY_OPS}")
    return [(x, p) for x, p in rv_items if bool(f(x, a))], f"{op} {sp.sstr(a)}"


def pmf(rv: DiscreteRV, op: str = "=", a=0, b=None) -> Result:
    sel, q = select(rv.items(), op, a, b)
    v = sum((p for _, p in sel), sp.Integer(0))
    return Result(v, [step("pmf", name=rv.name, q=q, v=v)])


def cdf(rv: DiscreteRV, x) -> Result:
    x = to_sympy(x)
    v = sum((p for t, p in rv.items() if t <= x), sp.Integer(0))
    return Result(v, [step("cdf", name=rv.name, x=x, v=v)])


def _moment(rv: DiscreteRV, k: int, center: sp.Expr = sp.S.Zero) -> sp.Expr:
    return sp.nsimplify(sum(((x - center) ** k * p for x, p in rv.items()), sp.Integer(0)))


def expectation(rv: DiscreteRV) -> Result:
    v = _moment(rv, 1)
    expr = " + ".join(f"{sp.sstr(x)}×{sp.sstr(p)}" for x, p in rv.items())
    return Result(v, [step("esp", name=rv.name, expr=expr, v=v)])


def variance(rv: DiscreteRV) -> Result:
    m1, m2 = _moment(rv, 1), _moment(rv, 2)
    v = sp.simplify(m2 - m1**2)
    steps = expectation(rv).steps + [step("moment", name=rv.name, k=2, v=m2)]
    return Result(v, steps + [step("var", name=rv.name, m2=m2, m1=m1, v=v)])


def std(rv: DiscreteRV) -> Result:
    var = variance(rv)
    v = sp.sqrt(var.value)
    return Result(v, var.steps + [step("std", name=rv.name, v=v)])


def moment(rv: DiscreteRV, k: int, central: bool = False) -> Result:
    if not isinstance(k, int) or k < 1:
        raise EngineError(f"order k must be an integer >= 1, got {k!r}")
    if central:
        v = sp.simplify(_moment(rv, k, _moment(rv, 1)))
        return Result(v, [step("cmoment", name=rv.name, k=k, v=v)])
    v = _moment(rv, k)
    return Result(v, [step("moment", name=rv.name, k=k, v=v)])


def _combine(a: DiscreteRV, b: DiscreteRV, f, key: str, name: str) -> Result:
    law: dict[sp.Expr, sp.Expr] = defaultdict(lambda: sp.Integer(0))
    for x, p in a.items():
        for y, q in b.items():
            law[sp.nsimplify(f(x, y))] += p * q
    out = DiscreteRV(dict(law), name)
    return Result(
        sp.Integer(len(out.law)),
        [step(key), step("rv", name=name, law=out.fmt())],
        obj=out,
        warnings=["independence assumed"],
    )


def sum_independent(a: DiscreteRV, b: DiscreteRV, name: str = "S") -> Result:
    return _combine(a, b, lambda x, y: x + y, "sum_indep", name)


def product_independent(a: DiscreteRV, b: DiscreteRV, name: str = "P") -> Result:
    return _combine(a, b, lambda x, y: x * y, "prod_indep", name)
