"""Metrics per model x setting from graded rows."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

import numpy as np


def _p(xs: list[float], q: float) -> float:
    return float(np.percentile(xs, q)) if xs else 0.0


def table(rows: list[dict[str, Any]]) -> dict[tuple[str, str], dict[str, Any]]:
    groups: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        groups[(r["model"], r["setting"])].append(r)
    out = {}
    for key, rs in sorted(groups.items()):
        solv = [r for r in rs if r["expected_status"] == "answered"]
        n = len(solv)
        c = sum(r["correct"] for r in solv)
        a = sum(r["answered"] for r in solv)
        calls = sum(r["tool_calls"] for r in rs)
        errs = sum(r["tool_errors"] for r in rs)
        clar = [
            r
            for r in rs
            if r["expected_status"] in ("clarify", "answered")
            and r["family"] == "side-clarification"
        ]
        asked = [r for r in clar if r["status"] == "clarify"]
        should = [r for r in clar if r["expected_status"] == "clarify"]
        tp = sum(r["expected_status"] == "clarify" for r in asked)
        rec_c = [r for r in solv if r["retrieved"] and r["gold_chunks"]]
        out[key] = {
            "N": n,
            "correct": c,
            "answered": a,
            "accuracy": c / n if n else 0.0,
            "accuracy_when_answering": c / a if a else 0.0,
            "coverage": a / n if n else 0.0,
            "raw_accuracy": sum(r["correct_raw"] for r in solv) / n if n else 0.0,
            "provenance_fail": sum(not r["provenance_ok"] for r in solv),
            "tool_validity": (calls - errs) / calls if calls else None,
            "tool_calls_per_problem": calls / len(rs) if rs else 0.0,
            "retries": errs,
            "cap_hits": sum(r["cap_hit"] for r in rs),
            "errors": sum(r["status"] == "error" for r in rs),
            "clarify_precision": tp / len(asked) if asked else None,
            "clarify_recall": tp / len(should) if should else None,
            "recall5_chunks": (
                sum(bool(set(r["retrieved"]) & set(r["gold_chunks"])) for r in rec_c) / len(rec_c)
            )
            if rec_c
            else None,
            "tokens_in": sum(r["tokens_in"] for r in rs) / len(rs),
            "tokens_out": sum(r["tokens_out"] for r in rs) / len(rs),
            "latency_p50": _p([r["seconds"] for r in rs], 50),
            "latency_p90": _p([r["seconds"] for r in rs], 90),
            "figures_ok": (lambda fs: sum(fs) / len(fs) if fs else None)(
                [r["figure_ok"] for r in rs if r["figure_ok"] is not None]
            ),
        }
    return out


def by_family(rows: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    acc: dict[str, dict[str, list[bool]]] = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["expected_status"] == "answered":
            acc[r["family"]][f"{r['model']}/{r['setting']}"].append(r["correct"])
    return {f: {k: sum(v) / len(v) for k, v in d.items()} for f, d in sorted(acc.items())}
