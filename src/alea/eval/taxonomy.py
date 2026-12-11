"""Error taxonomy for failed attempts: automatic first guess + a CSV for human labelling.

Categories (plan M9): misread problem, wrong model, wrong tool, tool misuse, arithmetic, format.
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

CATEGORIES = (
    "format",
    "tool misuse",
    "wrong tool",
    "wrong model",
    "misread problem",
    "arithmetic",
    "unclassified",
)


def classify(row: dict, rec: dict, judge: dict | None = None) -> str:
    """First guess from the trace (and the interpretation judge when available). Humans confirm in the CSV."""
    if rec.get("status") == "error" and (
        "alea_final" in (rec.get("error") or "")
        or rec.get("final") is None
        and not rec.get("tool_calls")
    ):
        return "format"
    if row["cap_hit"] or (row["tool_errors"] and rec.get("status") == "error"):
        return "tool misuse"
    if row["expected_status"] == "answered" and rec.get("status") in ("clarify", "abstain"):
        return "misread problem"
    tools_on = rec.get("config", {}).get("setting", {}).get("tools")
    called = {c["name"] for c in rec.get("tool_calls", []) if not c["is_error"]}
    if tools_on and row["required_tools"] and not (called & set(row["required_tools"])):
        return "wrong tool"
    if judge and judge.get("parsed") and judge["parsed"].get("model_pass") is False:
        return "wrong model"
    if judge and judge.get("parsed") and judge["parsed"].get("model_pass") is True:
        return "arithmetic"
    if not tools_on:
        return "arithmetic"  # no tools: a right reading with a wrong number is the usual case; the judge refines it
    return "unclassified"


def write(
    rows: list[dict], recs: list[dict], out: Path, judges: dict[str, dict] | None = None
) -> Counter:
    judges = judges or {}
    by = {(r["model"], r["setting"], r["problem_id"]): r for r in recs}
    counts: Counter = Counter()
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "model",
                "setting",
                "problem_id",
                "family",
                "status",
                "answer",
                "reason",
                "auto_category",
                "human_category",
                "note",
            ]
        )
        for r in rows:
            if r["correct"] or r["expected_status"] != "answered":
                continue
            rec = by[(r["model"], r["setting"], r["problem_id"])]
            cat = classify(r, rec, judges.get(f"{r['model']}/{r['setting']}/{r['problem_id']}"))
            counts[(r["model"], r["setting"], cat)] += 1
            ans = ((rec.get("final") or {}).get("answer") or {}).get("value")
            w.writerow(
                [
                    r["model"],
                    r["setting"],
                    r["problem_id"],
                    r["family"],
                    r["status"],
                    json.dumps(ans, ensure_ascii=False),
                    r["reason"],
                    cat,
                    "",
                    "",
                ]
            )
    return counts
