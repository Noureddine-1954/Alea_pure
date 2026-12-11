"""Joint laws of a discrete pair (X, Y) (chapter 4, covariance also chapter 6)."""

from __future__ import annotations

from dataclasses import dataclass

import sympy as sp

from alea.engine.discrete import DiscreteRV, _moment
from alea.engine.steps import EngineError, Result, step, to_sympy


@dataclass
class Joint:
    xs: list[sp.Expr]
    ys: list[sp.Expr]
    table: list[list[sp.Expr]]  # table[i][j] = P(X = xs[i], Y = ys[j])

    def px(self) -> list[sp.Expr]:
        return [sum(row, sp.Integer(0)) for row in self.table]

    def py(self) -> list[sp.Expr]:
        return [sum((row[j] for row in self.table), sp.Integer(0)) for j in range(len(self.ys))]

    def e(self, f) -> sp.Expr:
        return sp.nsimplify(
            sum(
                (
                    f(x, y) * self.table[i][j]
                    for i, x in enumerate(self.xs)
                    for j, y in enumerate(self.ys)
                ),
                sp.Integer(0),
            )
        )


def make_joint(x_values, y_values, table) -> Result:
    xs, ys = [to_sympy(v) for v in x_values], [to_sympy(v) for v in y_values]
    if len(set(xs)) != len(xs) or len(set(ys)) != len(ys):
        raise EngineError("x_values and y_values must be distinct")
    if len(table) != len(xs) or any(len(r) != len(ys) for r in table):
        raise EngineError(
            f"table must have {len(xs)} rows of {len(ys)} entries (rows = x values, columns = y values)"
        )
    t = [[to_sympy(p) for p in row] for row in table]
    if any(p < 0 or p > 1 for row in t for p in row):
        raise EngineError("every entry must be in [0, 1]")
    tot = sp.nsimplify(sum(p for row in t for p in row))
    if tot != 1:
        raise EngineError(f"table entries sum to {sp.sstr(tot)}, expected 1")
    j = Joint(xs, ys, t)
    return Result(sp.Integer(len(xs) * len(ys)), [], obj=j)


def marginal(j: Joint, variable: str = "X") -> Result:
    if variable not in ("X", "Y"):
        raise EngineError("variable must be 'X' or 'Y'")
    vals, probs = (j.xs, j.px()) if variable == "X" else (j.ys, j.py())
    rv = DiscreteRV({v: p for v, p in zip(vals, probs, strict=True) if p != 0}, variable)
    return Result(
        sp.Integer(len(rv.law)),
        [step("marg", var=variable), step("rv", name=variable, law=rv.fmt())],
        obj=rv,
    )


def conditional_law(j: Joint, variable: str, given_value) -> Result:
    """Law of `variable` given the other variable equals given_value."""
    if variable not in ("X", "Y"):
        raise EngineError("variable must be 'X' or 'Y'")
    g = to_sympy(given_value)
    if variable == "X":
        if g not in j.ys:
            raise EngineError(f"Y = {sp.sstr(g)} is not a value of Y")
        k = j.ys.index(g)
        col, vals, pc, cond = [row[k] for row in j.table], j.xs, j.py()[k], f"Y={sp.sstr(g)}"
    else:
        if g not in j.xs:
            raise EngineError(f"X = {sp.sstr(g)} is not a value of X")
        k = j.xs.index(g)
        col, vals, pc, cond = j.table[k], j.ys, j.px()[k], f"X={sp.sstr(g)}"
    if pc == 0:
        raise EngineError(f"P({cond}) = 0: cannot condition on it")
    rv = DiscreteRV({v: p / pc for v, p in zip(vals, col, strict=True)}, f"{variable}|{cond}")
    return Result(
        pc,
        [step("condlaw", var=variable, cond=cond), step("rv", name=rv.name, law=rv.fmt())],
        obj=rv,
    )


def covariance(j: Joint) -> Result:
    ex, ey, exy = j.e(lambda x, y: x), j.e(lambda x, y: y), j.e(lambda x, y: x * y)
    v = sp.simplify(exy - ex * ey)
    return Result(v, [step("cov", exy=exy, ex=ex, ey=ey, v=v)])


def correlation(j: Joint) -> Result:
    cov = covariance(j)
    vx = _moment(marginal(j, "X").obj, 2) - _moment(marginal(j, "X").obj, 1) ** 2
    vy = _moment(marginal(j, "Y").obj, 2) - _moment(marginal(j, "Y").obj, 1) ** 2
    if vx == 0 or vy == 0:
        raise EngineError("a variance is 0: the correlation is not defined")
    v = sp.simplify(cov.value / sp.sqrt(vx * vy))
    return Result(v, cov.steps + [step("corr", v=v)])


def joint_independent(j: Joint) -> Result:
    px, py = j.px(), j.py()
    for i, x in enumerate(j.xs):
        for k, y in enumerate(j.ys):
            if j.table[i][k] != px[i] * py[k]:
                s = step("jindep_no", x=x, y=y, pxy=j.table[i][k], prod=px[i] * py[k])
                return Result(sp.false, [s])
    return Result(sp.true, [step("jindep_yes")])
