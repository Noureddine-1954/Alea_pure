"""Problem families ("Moulinette"): parameter generator + French statement + metadata."""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from alea.bench.keys import KEYS, load_all


@dataclass
class Family:
    id: str
    chapter: int
    gen: Callable[[random.Random], dict[str, Any]]
    fr: Callable[[dict], str]
    model: Callable[[dict], str]
    gold_chunks: list[str]
    tools: list[str]
    answer_type: str = "rational"
    tolerance: Any = "exact"
    assumptions: list[str] = field(default_factory=list)
    difficulty: int = 1


FAMILIES: dict[str, Family] = {}


def fam(**kw) -> None:
    f = Family(**kw)
    FAMILIES[f.id] = f


def load() -> dict[str, Family]:
    from alea.bench.families import ch1, ch2, ch4, ch5, ch6  # noqa: F401

    load_all()
    return FAMILIES


def make_problem(f: Family, idx: int, seed: int, tries: int = 50) -> dict[str, Any]:
    """Problem record number idx of a family (deterministic in seed and idx)."""
    rng = random.Random(f"{f.id}:{seed}:{idx}")
    params = f.gen(rng)
    value = KEYS[f.id][0](params)
    answer_type = "distribution" if isinstance(value, dict) else f.answer_type
    return {
        "id": f"{f.id}-{idx:03d}",
        "family": f.id,
        "chapter": f.chapter,
        "lang": "fr",
        "statement": f.fr(params),
        "expected_status": "answered",
        "answer": {"type": answer_type, "value": value},
        "tolerance": f.tolerance,
        "interpretation": {"model": f.model(params), "assumptions": list(f.assumptions)},
        "gold_chunks": list(f.gold_chunks),
        "required_tools": list(f.tools),
        "difficulty": f.difficulty,
        "source": "generated",
        "params": params,
    }


def generate(f: Family, n: int = 5, seed: int = 0) -> list[dict[str, Any]]:
    """n problems with distinct statements."""
    out, seen, idx = [], set(), 0
    while len(out) < n and idx < n * 20:
        p = make_problem(f, idx, seed)
        idx += 1
        if p["statement"] not in seen:
            seen.add(p["statement"])
            p["id"] = f"{f.id}-{len(out) + 1:03d}"
            out.append(p)
    return out
