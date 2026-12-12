"""Presentation charts of the report (synthetic rows: a rendering test, not a result)."""

from alea.eval import metrics as M
from alea.eval.report import modes_chart, outcome, outcomes_chart, wilson


def _rows():
    rows = []
    for s, (c, w, e) in {
        "s1": (2, 1, 1),
        "s2": (3, 1, 0),
        "s3": (3, 0, 1),
        "s4": (4, 0, 0),
    }.items():
        for i, o in enumerate(["c"] * c + ["w"] * w + ["e"] * e):
            rows.append({
                "problem_id": f"p{i}", "family": "f", "chapter": 1, "model": "m", "setting": s,
                "status": "error" if o == "e" else "answered", "expected_status": "answered",
                "answered": o != "e", "correct": o == "c", "correct_raw": o == "c",
                "provenance_ok": True, "tool_calls": 0, "tool_errors": 0, "cap_hit": False,
                "tokens_in": 1, "tokens_out": 1, "seconds": 1.0, "retrieved": [], "gold_chunks": [],
                "required_tools": [], "figure_ok": None,
            })  # fmt: skip
    return rows


def test_wilson():
    lo, hi = wilson(12, 13)
    assert 0.66 < lo < 0.67 and 0.98 < hi < 0.99  # textbook Wilson interval for 12/13
    assert wilson(0, 0) == (0.0, 0.0)
    assert wilson(5, 5)[1] <= 1.0


def test_outcome_and_charts(tmp_path):
    rows = _rows()
    assert [outcome(r) for r in rows if r["setting"] == "s1"] == [
        "correct",
        "correct",
        "wrong",
        "error",
    ]
    modes_chart(M.table(rows), tmp_path / "a.png", "test")
    outcomes_chart(rows, tmp_path / "b.png")
    assert (tmp_path / "a.png").stat().st_size > 10_000 and (
        tmp_path / "b.png"
    ).stat().st_size > 5_000
