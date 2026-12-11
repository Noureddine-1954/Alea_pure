"""Whitelisted expression grammar: no model-written code ever reaches eval."""

from __future__ import annotations

import re

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

from alea.engine.steps import EngineError

FUNCS = {
    "abs": sp.Abs,
    "Abs": sp.Abs,
    "max": sp.Max,
    "min": sp.Min,
    "sqrt": sp.sqrt,
    "exp": sp.exp,
    "log": sp.log,
    "ln": sp.log,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "atan": sp.atan,
    "arctan": sp.atan,
    "pi": sp.pi,
    "E": sp.E,
    "e": sp.E,
    "oo": sp.oo,
    "inf": sp.oo,
    "floor": sp.floor,
    "factorial": sp.factorial,
    "binomial": sp.binomial,
    "gamma": sp.gamma,
}
TOKEN = re.compile(r"[A-Za-z_][A-Za-z_0-9]*")
ALLOWED_CHARS = re.compile(r"^[0-9A-Za-z_+\-*/^().,\s]*$")


def parse(s: str, variables: tuple[str, ...] = ("x",)) -> sp.Expr:
    if not isinstance(s, str) or not s.strip():
        raise EngineError("expression must be a non-empty string")
    if len(s) > 300:
        raise EngineError("expression is too long (max 300 characters)")
    if not ALLOWED_CHARS.match(s) or "__" in s:
        raise EngineError(
            f"expression {s!r} has forbidden characters; use numbers, {', '.join(variables)}, + - * / ^ ( )"
        )
    names = set(TOKEN.findall(s))
    bad = names - set(FUNCS) - set(variables)
    if bad:
        allowed = ", ".join(
            sorted(set(variables) | {"abs", "max", "min", "sqrt", "exp", "log", "pi", "e"})
        )
        raise EngineError(f"unknown name(s) {sorted(bad)} in {s!r}; allowed: {allowed}")
    local = dict(FUNCS)
    local.update({v: sp.Symbol(v, real=True) for v in variables})
    try:
        e = parse_expr(
            s.replace(",", ", "),
            local_dict=local,
            global_dict={
                "Integer": sp.Integer,
                "Float": sp.Float,
                "Rational": sp.Rational,
                "Symbol": sp.Symbol,
            },
            transformations=standard_transformations
            + (convert_xor, implicit_multiplication_application),
            evaluate=True,
        )
    except Exception as ex:  # parse errors of all kinds become one clear message
        raise EngineError(f"cannot parse expression {s!r}: {type(ex).__name__}") from ex
    return sp.nsimplify(e, rational=True) if e.has(sp.Float) else e


def symbol(name: str = "x") -> sp.Symbol:
    return sp.Symbol(name, real=True)
