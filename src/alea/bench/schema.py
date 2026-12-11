"""Problem record schema and linter."""

from __future__ import annotations

import re
from functools import cache
from typing import Any, Literal

import sympy as sp
from pydantic import BaseModel, ConfigDict, ValidationError

TYPES = Literal[
    "rational", "real", "integer", "set", "interval", "expression", "distribution", "text"
]


class Answer(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: TYPES
    value: Any


class Interpretation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    model: str
    assumptions: list[str] = []


class Problem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    family: str
    chapter: int
    lang: Literal["fr", "en"]
    statement: str
    expected_status: Literal["answered", "clarify", "abstain"]
    answer: Answer | None
    tolerance: Literal["exact"] | dict[Literal["rel", "abs"], float]
    interpretation: Interpretation | None = None
    gold_chunks: list[str] = []
    required_tools: list[str] = []
    difficulty: int = 1
    source: Literal["authored", "course-adapted", "generated", "MATH"]
    params: dict[str, Any] | None = None
    key_family: str | None = None  # side sets: family whose key computed the answer
    figure: dict[str, Any] | None = None  # figure tasks: expected spec


@cache
def _slide_ids() -> frozenset[str]:
    from alea.rag.chunk import CLEAN
    from alea.rag.mdlint import slide_ids

    return frozenset(
        i for p in CLEAN.glob("ch*.md") for i in slide_ids(p.read_text(encoding="utf-8"))
    )


def _tool_names() -> set[str]:
    from alea.tools import TOOLS

    return set(TOOLS)


def lint(rec: dict[str, Any]) -> list[str]:
    """Return a list of problems with the record (empty if clean)."""
    try:
        p = Problem.model_validate(rec)
    except ValidationError as e:
        return [
            f"{rec.get('id', '?')}: {'.'.join(map(str, err['loc']))}: {err['msg']}"
            for err in e.errors()
        ]
    errs = []
    if not p.id.startswith(p.family):
        errs.append(f"id {p.id} does not start with its family {p.family}")
    m = re.match(r"ch(\d)-", p.family)
    if not 1 <= p.chapter <= 6 or (m and int(m.group(1)) != p.chapter):
        errs.append(f"chapter {p.chapter} does not match family {p.family}")
    if not p.statement.strip():
        errs.append("empty statement")
    if (p.expected_status == "answered") != (p.answer is not None):
        errs.append("answer must be given exactly when expected_status is answered")
    if p.answer is not None:
        v = p.answer.value
        if p.answer.type == "distribution":
            if not isinstance(v, dict) or sp.nsimplify(sum(sp.sympify(q) for q in v.values())) != 1:
                errs.append("distribution values must sum to 1")
        elif p.answer.type in ("rational", "integer", "real", "expression"):
            try:
                x = sp.sympify(str(v))
                if x.free_symbols:
                    errs.append(f"answer {v} has free symbols")
                if p.answer.type == "integer" and not x.is_integer:
                    errs.append(f"answer {v} is not an integer")
                if p.answer.type == "rational" and not x.is_rational:
                    errs.append(f"answer {v} is not rational")
            except (sp.SympifyError, TypeError):
                errs.append(f"answer {v!r} does not parse")
        if p.answer.type == "real" and p.tolerance == "exact":
            errs.append("real answers need a tolerance")
    bad = [c for c in p.gold_chunks if c not in _slide_ids()]
    if bad:
        errs.append(f"unknown gold chunks {bad}")
    bad = [t for t in p.required_tools if t not in _tool_names()]
    if bad:
        errs.append(f"unknown tools {bad}")
    return [f"{p.id}: {e}" for e in errs]
