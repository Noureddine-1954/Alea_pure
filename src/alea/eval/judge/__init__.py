"""Judge prompts and calls. The judge model must be from a different family than the judged model."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

PROMPTS = Path(__file__).parent / "prompts"
FAMILY = {"qwen": "qwen", "gpt-oss": "gpt-oss"}


def family(model: str) -> str:
    return next((v for k, v in FAMILY.items() if k in model), model)


def check_pair(judge: str, judged: str) -> None:
    if family(judge) == family(judged):
        raise ValueError(
            f"judge {judge} is from the same family as {judged}; use a different family"
        )


def _json(text: str) -> dict | None:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None


def interpretation_prompt(problem: dict, record: dict) -> str:
    interp = problem.get("interpretation") or {}
    final = record.get("final") or {}
    return (
        (PROMPTS / "interpretation.md")
        .read_text(encoding="utf-8")
        .format(
            statement=problem["statement"],
            model=interp.get("model", ""),
            assumptions=json.dumps(interp.get("assumptions", []), ensure_ascii=False),
            answer=(record.get("answer_text") or "")[:6000],
            stated=json.dumps(final.get("assumptions", []), ensure_ascii=False),
        )
    )


def rubric_prompt(problem: dict, record: dict) -> str:
    return (
        (PROMPTS / "rubric.md")
        .read_text(encoding="utf-8")
        .format(
            statement=problem["statement"],
            rubric=(problem.get("interpretation") or {}).get("model", ""),
            answer=(record.get("answer_text") or "")[:6000],
        )
    )


def judge_one(adapter: Any, prompt: str) -> dict[str, Any]:
    r = adapter.chat([{"role": "user", "content": prompt}], None)
    parsed = _json(r["message"]["content"])
    return {"parsed": parsed, "raw": r["message"]["content"][:2000], "ok": parsed is not None}
