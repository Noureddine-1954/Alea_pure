"""Counting (chapter 1): factorial, arrangements, permutations, combinations, inclusion-exclusion."""

from __future__ import annotations

from itertools import combinations as _subsets
from math import comb, perm, prod
from math import factorial as _fact

import sympy as sp

from alea.engine.steps import EngineError, Result, step


def _int(name: str, v, lo: int = 0, hi: int | None = None) -> int:
    if isinstance(v, bool) or not isinstance(v, int):
        if isinstance(v, float) and v.is_integer():
            v = int(v)
        else:
            raise EngineError(f"{name} must be an integer, got {v!r}")
    if v < lo or (hi is not None and v > hi):
        rng = f"{lo} <= {name}" + (f" <= {hi}" if hi is not None else "")
        raise EngineError(f"{name} = {v} is out of range, expected {rng}")
    return v


def factorial(n: int) -> Result:
    n = _int("n", n, 0, 1000)
    v = sp.Integer(_fact(n))
    return Result(v, [step("factorial", n=n, v=v)])


def arrangements(n: int, p: int, repetition: bool = False) -> Result:
    n, p = _int("n", n), _int("p", p)
    if repetition:
        v = sp.Integer(n**p)
        return Result(v, [step("arr_rep", n=n, p=p, v=v)])
    if p > n:
        raise EngineError(f"without repetition p must be <= n, got p = {p} > n = {n}")
    v = sp.Integer(perm(n, p))
    return Result(v, [step("arr_norep", n=n, p=p, v=v)])


def permutations(n: int | None = None, counts: list[int] | None = None) -> Result:
    if counts:
        counts = [_int("counts[i]", c) for c in counts]
        tot = sum(counts)
        if n is not None and _int("n", n) != tot:
            raise EngineError(f"counts sum to {tot}, expected n = {n}")
        v = sp.Integer(_fact(tot) // prod(_fact(c) for c in counts))
        den = "".join(f"{c}!" for c in counts)
        return Result(v, [step("perm_rep", n=tot, den=den, v=v)])
    if n is None:
        raise EngineError("give n or counts")
    n = _int("n", n, 0, 1000)
    v = sp.Integer(_fact(n))
    return Result(v, [step("perm", n=n, v=v)])


def combinations(n: int, p: int, repetition: bool = False) -> Result:
    n, p = _int("n", n), _int("p", p)
    if repetition:
        if n == 0 and p > 0:
            raise EngineError("with repetition n must be >= 1")
        v = sp.Integer(comb(n + p - 1, p))
        return Result(v, [step("comb_rep", n=n, p=p, v=v)])
    if p > n:
        raise EngineError(f"without repetition p must be <= n, got p = {p} > n = {n}")
    v = sp.Integer(comb(n, p))
    return Result(v, [step("comb_norep", n=n, p=p, v=v)])


def multinomial(n: int, parts: list[int]) -> Result:
    n = _int("n", n)
    parts = [_int("parts[i]", x) for x in parts]
    if sum(parts) != n:
        raise EngineError(f"parts sum to {sum(parts)}, expected n = {n}")
    v = sp.Integer(_fact(n) // prod(_fact(x) for x in parts))
    return Result(v, [step("multinomial", n=n, den="".join(f"{x}!" for x in parts), v=v)])


def inclusion_exclusion(sizes: dict[str, int | float | str]) -> Result:
    """sizes: keys 'A','B','C','A&B','A&C','B&C','A&B&C' (2 or 3 sets). Values are counts or probabilities."""
    singles = sorted(k for k in sizes if "&" not in k)
    if len(singles) not in (2, 3):
        raise EngineError(f"need 2 or 3 sets, got {len(singles)}: {singles}")
    from alea.engine.steps import to_sympy

    def get(keys: tuple[str, ...]) -> sp.Expr:
        for k in sizes:
            if sorted(k.split("&")) == sorted(keys):
                return to_sympy(sizes[k])
        raise EngineError(f"missing size of {'&'.join(keys)}")

    total, expr = sp.Integer(0), []
    for r in range(1, len(singles) + 1):
        for keys in _subsets(singles, r):
            s = get(keys)
            if s < 0:
                raise EngineError(f"size of {'&'.join(keys)} must be >= 0, got {s}")
            sign = 1 if r % 2 else -1
            total += sign * s
            expr.append(("+" if sign > 0 else "-") + f" {sp.sstr(s)}")
    for keys in _subsets(singles, 2):  # consistency: intersection not bigger than its sets
        if get(keys) > min(get((k,)) for k in keys):
            raise EngineError(f"size of {'&'.join(keys)} exceeds the size of one of its sets")
    if len(singles) == 3 and get(tuple(singles)) > min(get(k) for k in _subsets(singles, 2)):
        raise EngineError("size of the triple intersection exceeds a pairwise intersection")
    return Result(total, [step("incl_excl", expr=" ".join(expr).lstrip("+ "), v=total)])
