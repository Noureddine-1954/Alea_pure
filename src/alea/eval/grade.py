"""Automatic graders: final answer vs key, S3/S4 number provenance, clarification, figure specs."""

from __future__ import annotations

import re
from typing import Any

import sympy as sp

BOOL = {
    "true": True,
    "oui": True,
    "yes": True,
    "vrai": True,
    "independants": True,
    "indépendants": True,
    "false": False,
    "non": False,
    "no": False,
    "faux": False,
}


def to_num(v: Any) -> sp.Expr | None:
    """Parse an answer value (string/number, French decimal comma, simple LaTeX) into a sympy number."""
    if isinstance(v, bool) or v is None:
        return None
    s = str(v).strip().strip("$").replace("\\,", "").replace("\\!", "").replace(" ", "")
    s = re.sub(r"\\[dt]?frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", s)
    s = (
        s.replace("\\sqrt", "sqrt")
        .replace("\\pi", "pi")
        .replace("\\left", "")
        .replace("\\right", "")
    )
    s = (
        s.replace("{", "(")
        .replace("}", ")")
        .replace("^", "**")
        .replace("e**", "E**")
        .replace("\\cdot", "*")
        .replace("×", "*")
    )
    pct = s.endswith("%")
    s = s.removesuffix("%")
    if re.fullmatch(r"-?\d+,\d+", s):
        s = s.replace(",", ".")
    if pct:
        s = f"({s})/100"
    try:
        x = sp.sympify(
            s,
            locals={"e": sp.E, "E": sp.E, "exp": sp.exp, "sqrt": sp.sqrt, "pi": sp.pi},
            rational=True,
        )
    except (sp.SympifyError, TypeError, SyntaxError, AttributeError, ValueError):
        return None
    return x if x.is_number else None


def _close(a: sp.Expr, b: sp.Expr, tol: Any) -> bool:
    if sp.simplify(a - b) == 0:
        return True
    if tol == "exact":
        return False
    fa, fb = float(sp.N(a, 20)), float(sp.N(b, 20))
    if "abs" in tol and abs(fa - fb) <= tol["abs"] + 1e-12:
        return True
    return "rel" in tol and abs(fa - fb) <= tol["rel"] * max(abs(fb), 1e-12)


def answer_correct(problem: dict, final: dict | None) -> tuple[bool, str]:
    exp = problem.get("expected_status", "answered")
    if final is None:
        return False, "no final block"
    if exp != "answered":
        return final.get("status") == exp, f"status {final.get('status')} (expected {exp})"
    if final.get("status") != "answered":
        return False, f"status {final.get('status')}"
    key, got = problem["answer"], (final.get("answer") or {}).get("value")
    typ = key["type"]
    if typ == "text":
        g, k = BOOL.get(str(got).strip().lower()), BOOL.get(str(key["value"]).lower())
        if k is not None:
            return g == k, f"{got} vs {key['value']}"
        return False, "text answers are judged, not auto-graded"
    if typ == "distribution":
        if not isinstance(got, dict):
            return False, "expected a distribution object"
        gk = {str(to_num(x)): to_num(p) for x, p in got.items()}
        kk = {str(to_num(x)): to_num(p) for x, p in key["value"].items()}
        ok = set(gk) == set(kk) and all(
            gk[x] is not None and _close(gk[x], kk[x], problem.get("tolerance", "exact"))
            for x in kk
        )
        return ok, "distribution compared value by value"
    if typ in ("set", "interval"):
        return str(got).replace(" ", "") == str(key["value"]).replace(" ", ""), "string compare"
    g, k = to_num(got), to_num(key["value"])
    if g is None:
        return False, f"cannot read answer {got!r}"
    tol = problem.get("tolerance", "exact")
    if tol == "exact" and typ == "expression":
        tol = {"rel": 1e-6}  # exact symbolic match, or a decimal with >= 6 significant digits
    return _close(g, k, tol), f"{got} vs {key['value']}"


def _tool_numbers(record: dict) -> list[sp.Expr]:
    out = []
    for c in record.get("tool_calls", []):
        if c["is_error"]:
            continue
        r = c["result"]
        for f in ("exact", "decimal", "value", "exact_value"):
            if f in r and (x := to_num(r[f])) is not None:
                out.append(x)
        for f in ("phi_exact", "z"):
            if f in r and (x := to_num(r[f])) is not None:
                out.append(x)
    return out


def provenance_ok(record: dict) -> tuple[bool, str]:
    """S3/S4: the final numeric answer must equal a value returned by a successful tool call."""
    final = record.get("final") or {}
    if final.get("status") != "answered":
        return True, "nothing answered"
    v = (final.get("answer") or {}).get("value")
    if isinstance(v, dict):
        vals = [to_num(p) for p in v.values()]
    else:
        vals = [to_num(v)]
    if any(x is None for x in vals):
        return True, "non-numeric answer"
    nums = _tool_numbers(record)
    for x in vals:
        if not any(
            sp.simplify(x - y) == 0
            or abs(float(sp.N(x - y))) <= 1e-6 * max(1.0, abs(float(sp.N(y))))
            for y in nums
        ):
            return False, f"{sp.sstr(x)} does not appear in any tool result"
    return True, "ok"


def figure_ok(problem: dict, record: dict) -> tuple[bool, str]:
    exp = problem.get("figure") or {}
    calls = [
        c
        for c in record.get("tool_calls", [])
        if not c["is_error"] and c["name"] == exp.get("tool")
    ]
    if not calls:
        return False, f"no successful {exp.get('tool')} call"
    import json

    for c in calls:
        spec = c["result"]["figure"]["spec"]
        args = json.loads(c["arguments"]) if isinstance(c["arguments"], str) else c["arguments"]
        checks = []
        if "type" in exp:
            checks.append(spec.get("type") == exp["type"])
        if "law" in exp:
            checks.append(
                args.get("law") == exp["law"]
                and all(
                    to_num(args.get("params", {}).get(k)) == to_num(v)
                    for k, v in exp["params"].items()
                )
            )
        if "shade" in exp:
            checks.append(spec.get("shade") == [float(x) for x in exp["shade"]])
        if "leaves" in exp:
            checks.append(spec.get("leaves") == exp["leaves"])
        if "regions" in exp:
            checks.append(
                {k: to_num(v) for k, v in spec.get("regions", {}).items()}
                == {k: to_num(v) for k, v in exp["regions"].items()}
            )
        if "table" in exp:
            checks.append(spec.get("table") == exp["table"])
        if "x" in exp:
            checks.append([float(v) for v in spec.get("x", [])] == [float(v) for v in exp["x"]])
        if "exact" in exp:
            checks.append(
                spec.get("exact") is not None and abs(spec["exact"] - exp["exact"]) < 1e-4
            )
        if all(checks):
            return True, "spec matches"
    return False, "figure spec differs from the expected one"


def grade(problem: dict, record: dict) -> dict[str, Any]:
    """One graded row: everything metrics need, computed from the problem and its trace record."""
    final = record.get("final")
    ok, why = answer_correct(problem, final)
    tools_on = bool(record["config"]["setting"]["tools"]) if "config" in record else False
    prov, prov_why = provenance_ok(record) if tools_on else (True, "no tools")
    fig = figure_ok(problem, record) if problem.get("figure") else None
    status = record.get("status", "error")
    return {
        "problem_id": problem["id"],
        "family": problem["family"],
        "chapter": problem.get("chapter"),
        "model": record["model"],
        "setting": record["setting"],
        "status": status,
        "expected_status": problem.get("expected_status", "answered"),
        "answered": status == "answered",
        "correct_raw": bool(ok),
        "reason": why,
        "provenance_ok": prov,
        "provenance_reason": prov_why,
        "correct": bool(ok) and prov and (fig is None or fig[0]),
        "figure_ok": None if fig is None else fig[0],
        "tool_calls": len(record.get("tool_calls", [])),
        "tool_errors": sum(c["is_error"] for c in record.get("tool_calls", [])),
        "cap_hit": "cap" in (record.get("error") or ""),
        "tokens_in": record.get("tokens", {}).get("prompt", 0),
        "tokens_out": record.get("tokens", {}).get("completion", 0),
        "seconds": record.get("seconds", 0.0),
        "retrieved": record.get("retrieved", []),
        "gold_chunks": problem.get("gold_chunks", []),
        "required_tools": problem.get("required_tools", []),
    }
