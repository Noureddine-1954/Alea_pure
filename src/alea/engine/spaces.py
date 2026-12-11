"""Finite sample spaces and events (chapters 1-2). Predicates use a fixed JSON grammar, never code."""

from __future__ import annotations

import operator
from dataclasses import dataclass
from itertools import combinations, permutations, product
from math import comb, perm, prod
from typing import Any

import sympy as sp

from alea.engine.steps import EngineError, Result, step, to_sympy

MAX_SPACE = 10**6
OPS = {
    "==": operator.eq,
    "!=": operator.ne,
    "<": operator.lt,
    "<=": operator.le,
    ">": operator.gt,
    ">=": operator.ge,
    "in": lambda a, b: a in b,
}
RANK_NAMES = {1: "A", 11: "J", 12: "Q", 13: "K"}
SUITS = ("H", "D", "S", "C")  # hearts, diamonds, spades, clubs
RED = {"H", "D"}


@dataclass(frozen=True)
class Card:
    rank: int
    suit: str

    def __str__(self) -> str:
        return f"{RANK_NAMES.get(self.rank, self.rank)}{self.suit}"

    def matches(self, x: Any) -> bool:
        if isinstance(x, int):
            return self.rank == x
        x = str(x)
        if x in SUITS:
            return self.suit == x
        if x in ("red", "rouge"):
            return self.suit in RED
        if x in ("black", "noir", "noire"):
            return self.suit not in RED
        if x in ("face", "figure"):
            return self.rank in (11, 12, 13)
        return str(self) == x or RANK_NAMES.get(self.rank) == x


@dataclass(frozen=True)
class Ball:
    color: str
    idx: int

    def __str__(self) -> str:
        return f"{self.color}{self.idx}"

    def matches(self, x: Any) -> bool:
        return self.color == str(x) or str(self) == str(x)


@dataclass
class Space:
    kind: str
    outcomes: list[tuple]
    weights: list[sp.Rational] | None  # None = equally likely
    ordered: bool = True

    def __len__(self) -> int:
        return len(self.outcomes)

    def prob(self, idx: frozenset[int]) -> sp.Rational:
        if self.weights is None:
            return sp.Rational(len(idx), len(self))
        return sum((self.weights[i] for i in idx), sp.Integer(0))


@dataclass
class Event:
    space: Space
    idx: frozenset[int]
    name: str = "A"

    def outcomes(self) -> list[tuple]:
        return [self.space.outcomes[i] for i in sorted(self.idx)]


def _num(v: Any) -> Any:
    return v.rank if isinstance(v, Card) else v


def _matches(item: Any, x: Any) -> bool:
    return item.matches(x) if isinstance(item, Card | Ball) else item == x


def _cmp(spec: dict, value: Any) -> bool:
    op = spec.get("op", "==")
    if op not in OPS:
        raise EngineError(f"unknown comparison {op!r}, expected one of {sorted(OPS)}")
    target = spec.get("value")
    if target is None:
        raise EngineError("comparison needs a 'value'")
    return OPS[op](value, target)


def eval_predicate(pred: dict, outcome: tuple) -> bool:
    """Grammar: sum|product|max|min: {op, value}; count: {of, op, value}; contains: X;
    position: {index, op, value}; distinct: true; all_equal: true; and/or: [..]; not: {..}."""
    if not isinstance(pred, dict) or len(pred) != 1:
        raise EngineError(
            "a predicate is an object with exactly one key, e.g. {'sum': {'op': '==', 'value': 7}}"
        )
    ((key, arg),) = pred.items()
    if key == "and":
        return all(eval_predicate(p, outcome) for p in arg)
    if key == "or":
        return any(eval_predicate(p, outcome) for p in arg)
    if key == "not":
        return not eval_predicate(arg, outcome)
    if key in ("sum", "product", "max", "min"):
        nums = [_num(v) for v in outcome]
        if not all(isinstance(v, int) for v in nums):
            raise EngineError(f"'{key}' needs numeric outcomes (dice, card ranks, custom numbers)")
        f = {"sum": sum, "product": prod, "max": max, "min": min}[key]
        return _cmp(arg, f(nums))
    if key == "count":
        return _cmp(arg, sum(_matches(v, arg.get("of")) for v in outcome))
    if key == "contains":
        return any(_matches(v, arg) for v in outcome)
    if key == "position":
        i = arg.get("index", 0)
        if not isinstance(i, int) or not 0 <= i < len(outcome):
            raise EngineError(f"position index must be in 0..{len(outcome) - 1}")
        v = outcome[i]
        if isinstance(v, Card | Ball) and arg.get("op", "==") == "==":
            return _matches(v, arg.get("value"))
        return _cmp(arg, _num(v))
    if key == "distinct":
        vals = [_num(v) if not isinstance(v, Ball) else v.color for v in outcome]
        return (len(set(vals)) == len(vals)) == bool(arg)
    if key == "all_equal":
        vals = [_num(v) if not isinstance(v, Ball) else v.color for v in outcome]
        return (len(set(vals)) == 1) == bool(arg)
    raise EngineError(
        f"unknown predicate {key!r}; allowed: sum, product, max, min, count, contains, position, distinct, all_equal, and, or, not"
    )


def _check_size(n: int) -> None:
    if n > MAX_SPACE:
        raise EngineError(
            f"space has {n} outcomes, more than the limit {MAX_SPACE}; use counting tools instead"
        )


def _weights(weights: list | None, k: int) -> list[sp.Rational] | None:
    if weights is None:
        return None
    w = [to_sympy(x) for x in weights]
    if len(w) != k:
        raise EngineError(f"expected {k} weights, got {len(w)}")
    if any(x < 0 for x in w):
        raise EngineError("weights must be >= 0")
    if sum(w) != 1:
        raise EngineError(f"weights sum to {sp.sstr(sum(w))}, expected 1")
    return w


def make_space(kind: str, params: dict | None = None, weights: list | None = None) -> Result:
    params = params or {}
    ordered = True
    if kind == "die":
        n, faces = params.get("n", 1), params.get("faces", 6)
        _check_size(faces**n)
        outs = list(product(range(1, faces + 1), repeat=n))
        w1 = _weights(weights, faces)
        w = None if w1 is None else [prod(w1[v - 1] for v in o) for o in outs]
    elif kind == "coins":
        n = params.get("n", 1)
        labels = params.get("labels", ["P", "F"])
        _check_size(2**n)
        outs = list(product(labels, repeat=n))
        w1 = _weights(weights, 2)
        w = None if w1 is None else [prod(w1[labels.index(v)] for v in o) for o in outs]
    elif kind == "cards":
        deck, k = params.get("deck", 52), params.get("draw", 1)
        ordered = params.get("ordered", False)
        ranks = list(range(1, 14)) if deck == 52 else [1, 7, 8, 9, 10, 11, 12, 13]
        if deck not in (32, 52):
            raise EngineError(f"deck must be 32 or 52, got {deck}")
        cards = [Card(r, s) for s in SUITS for r in ranks]
        _check_size(perm(deck, k) if ordered else comb(deck, k))
        outs = list(permutations(cards, k) if ordered else combinations(cards, k))
        w = None
        if weights is not None:
            raise EngineError("cards spaces are equally likely; weights are not allowed")
    elif kind == "urn":
        balls = params.get("balls")
        if not balls or not isinstance(balls, dict):
            raise EngineError("urn needs params.balls, e.g. {'red': 3, 'black': 5}")
        k = params.get("draws", 1)
        repl = params.get("replacement")
        if repl is None:
            raise EngineError(
                "urn needs params.replacement (true or false): say whether balls are put back"
            )
        ordered = params.get("ordered", True)
        items = [Ball(c, i + 1) for c, m in balls.items() for i in range(int(m))]
        N = len(items)
        if not repl and k > N:
            raise EngineError(f"cannot draw {k} balls without replacement from {N}")
        if repl and not ordered:
            raise EngineError(
                "draws with replacement must be ordered (unordered outcomes are not equally likely)"
            )
        size = N**k if repl else (perm(N, k) if ordered else comb(N, k))
        _check_size(size)
        if repl:
            outs = list(product(items, repeat=k))
        else:
            outs = list(permutations(items, k) if ordered else combinations(items, k))
        w = None
        if weights is not None:
            raise EngineError("urn spaces are equally likely; weights are not allowed")
    elif kind == "custom":
        raw = params.get("outcomes")
        if not raw:
            raise EngineError("custom space needs params.outcomes, a list of outcomes")
        _check_size(len(raw))
        outs = [tuple(o) if isinstance(o, list | tuple) else (o,) for o in raw]
        if len(set(outs)) != len(outs):
            raise EngineError("custom outcomes must be distinct")
        w = _weights(weights, len(outs))
    else:
        raise EngineError(f"unknown kind {kind!r}, expected die, coins, cards, urn or custom")
    sp_ = Space(kind, outs, w, ordered)
    eq = step("equi" if w is None else "weighted")
    return Result(sp.Integer(len(outs)), [step("space", kind=kind, size=len(outs), eq=eq)], obj=sp_)


def make_event(
    space: Space, outcomes: list | None = None, predicate: dict | None = None, name: str = "A"
) -> Result:
    if (outcomes is None) == (predicate is None):
        raise EngineError("give exactly one of outcomes or predicate")
    if predicate is not None:
        idx = frozenset(i for i, o in enumerate(space.outcomes) if eval_predicate(predicate, o))
    else:
        want = [tuple(o) if isinstance(o, list | tuple) else (o,) for o in outcomes]
        pos = {o: i for i, o in enumerate(space.outcomes)}
        pos.update({tuple(str(v) for v in o): i for i, o in enumerate(space.outcomes)})
        bad = [o for o in want if o not in pos]
        if bad:
            raise EngineError(f"outcomes not in the space: {bad[:3]}")
        idx = frozenset(pos[o] for o in want)
    ev = Event(space, idx, name)
    return Result(sp.Integer(len(idx)), [step("event", name=name, k=len(idx))], obj=ev)


def set_op(op: str, a: Event, b: Event | None = None) -> Result:
    if b is not None and a.space is not b.space:
        raise EngineError("events belong to different spaces")
    full = frozenset(range(len(a.space)))
    if op == "complement":
        idx, label = full - a.idx, f"{a.name}ᶜ"
    elif b is None:
        raise EngineError(f"{op} needs two events")
    elif op == "union":
        idx, label = a.idx | b.idx, f"{a.name}∪{b.name}"
    elif op == "inter":
        idx, label = a.idx & b.idx, f"{a.name}∩{b.name}"
    elif op == "diff":
        idx, label = a.idx - b.idx, f"{a.name}\\{b.name}"
    else:
        raise EngineError(f"unknown op {op!r}, expected union, inter, diff or complement")
    ev = Event(a.space, idx, label)
    return Result(sp.Integer(len(idx)), [step("setop", op=label, k=len(idx))], obj=ev)


def prob_event(ev: Event) -> Result:
    v = ev.space.prob(ev.idx)
    if ev.space.weights is None:
        s = step("prob_equi", k=len(ev.idx), n=len(ev.space), v=v)
    else:
        s = step("prob_sum", v=v)
    return Result(v, [s])
