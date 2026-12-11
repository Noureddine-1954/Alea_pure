"""Evaluation harness: graders, runner resume/shards, merge checks, statistics, report."""

import json

import pytest

from alea.agent.adapters.mock import MockAdapter, final_text, tool_call
from alea.agent.config import model_config
from alea.eval import runner as R
from alea.eval import stats as ST
from alea.eval.grade import answer_correct, figure_ok, grade, provenance_ok, to_num
from alea.eval.judge import _json, check_pair
from alea.eval.merge import MergeError, merge

P = {
    "id": "x-001",
    "family": "x",
    "expected_status": "answered",
    "answer": {"type": "rational", "value": "8/9"},
    "tolerance": "exact",
}


def fin(value, typ="rational", status="answered"):
    return {"status": status, "answer": {"type": typ, "value": value}}


@pytest.mark.parametrize(
    ("got", "ok"),
    [
        ("8/9", True),
        ("16/18", True),
        ("\\frac{8}{9}", True),
        ("0.888889", False),
        ("8/9 ", True),
        ("1", False),
        ("abc", False),
    ],
)
def test_rational_exact(got, ok):
    assert answer_correct(P, fin(got))[0] is ok


def test_real_tolerance_and_comma():
    p = {**P, "answer": {"type": "real", "value": "0.6915"}, "tolerance": {"abs": 2e-4}}
    assert answer_correct(p, fin("0,6914", "real"))[0]
    assert not answer_correct(p, fin("0.6950", "real"))[0]


def test_expression_symbolic_or_6_digits():
    p = {**P, "answer": {"type": "expression", "value": "1 - exp(-2)"}}
    assert answer_correct(p, fin("1-e^{-2}", "expression"))[0]
    assert answer_correct(p, fin("0.864665", "expression"))[0]
    assert not answer_correct(p, fin("0.86", "expression"))[0]


def test_distribution_and_text_and_status():
    p = {**P, "answer": {"type": "distribution", "value": {"0": "1/4", "1": "3/4"}}}
    assert answer_correct(p, fin({"0": "1/4", "1": "3/4"}, "distribution"))[0]
    assert not answer_correct(p, fin({"0": "1/2", "1": "1/2"}, "distribution"))[0]
    t = {**P, "answer": {"type": "text", "value": "true"}}
    assert (
        answer_correct(t, fin("oui", "text"))[0] and not answer_correct(t, fin("false", "text"))[0]
    )
    c = {**P, "expected_status": "clarify", "answer": None}
    assert answer_correct(c, {"status": "clarify"})[0] and not answer_correct(c, fin("1/6"))[0]
    assert answer_correct(P, None) == (False, "no final block")


def test_provenance():
    rec = {
        "final": fin("8/9"),
        "tool_calls": [{"is_error": False, "result": {"exact": "8/9", "decimal": "0.888889"}}],
    }
    assert provenance_ok(rec)[0]
    rec["final"] = fin("13/6")
    assert provenance_ok(rec) == (False, "13/6 does not appear in any tool result")
    rec["tool_calls"][0]["is_error"] = True
    rec["final"] = fin("8/9")
    assert not provenance_ok(rec)[0]


def test_figure_spec_check():
    prob = {
        "figure": {
            "tool": "plot_distribution",
            "type": "pmf",
            "law": "binomial",
            "params": {"n": 10, "p": "0.3"},
        }
    }
    call = {
        "name": "plot_distribution",
        "is_error": False,
        "arguments": json.dumps({"law": "binomial", "params": {"n": 10, "p": 0.3}}),
        "result": {"figure": {"spec": {"type": "pmf"}}},
    }
    assert figure_ok(prob, {"tool_calls": [call]})[0]
    call["arguments"] = json.dumps({"law": "binomial", "params": {"n": 10, "p": 0.4}})
    assert not figure_ok(prob, {"tool_calls": [call]})[0]


def test_to_num():
    assert to_num("12,5%") == to_num("1/8")
    assert to_num(True) is None and to_num("x + 1") is None


@pytest.fixture
def runs(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "RUNS", tmp_path)
    import alea.eval.merge as MG

    monkeypatch.setattr(MG, "RUNS", tmp_path)
    return tmp_path


def _script(n):
    return [{"content": final_text(value="8/9")} for _ in range(n)]


def test_runner_resumes_and_shards(runs):
    cfg = model_config("mock")
    a = MockAdapter(cfg, _script(10))
    r1 = R.run(
        "mock", "s1", "dev", "smoke", "t", shard="1/2", limit=3, adapter=a, echo=lambda *_: None
    )
    assert r1["ran"] == 3
    r2 = R.run(
        "mock", "s1", "dev", "smoke", "t", shard="1/2", limit=3, adapter=a, echo=lambda *_: None
    )
    assert r2["ran"] == 0  # resume: nothing left
    r3 = R.run(
        "mock", "s1", "dev", "smoke", "t", shard="2/2", limit=2, adapter=a, echo=lambda *_: None
    )
    assert r3["ran"] == 2
    ids = R.done_ids("t", "mock", "s1")
    assert len(ids) == 5
    assert (runs / "t/mock/s1/meta-shard-1of2.json").exists()
    with pytest.raises(ValueError, match="shard must be"):
        R.shard_of([], "3/2")


def test_merge_rejects_mixed_model_files(runs):
    d = runs / "m/mock/s1"
    d.mkdir(parents=True)
    row = {
        "model": "mock",
        "setting": "s1",
        "problem_id": "a",
        "commit": "c1",
        "model_sha256": "h1",
    }
    (d / "shard-1of2.jsonl").write_text(json.dumps(row) + "\n")
    (d / "shard-2of2.jsonl").write_text(
        json.dumps({**row, "problem_id": "b", "model_sha256": "h2"}) + "\n"
    )
    with pytest.raises(MergeError, match="different model files"):
        merge("m")
    (d / "shard-2of2.jsonl").write_text(
        json.dumps({**row, "problem_id": "b", "commit": "c2"}) + "\n"
    )
    with pytest.raises(MergeError, match="different commits"):
        merge("m")
    (d / "shard-2of2.jsonl").write_text(json.dumps({**row, "problem_id": "b"}) + "\n")
    assert len(merge("m").read_text().splitlines()) == 2


def test_stats():
    pairs = [("f1", True, False)] * 8 + [("f2", True, True)] * 5 + [("f3", False, True)] * 1
    m = ST.mcnemar(pairs)
    assert (m["a_only"], m["b_only"]) == (8, 1) and m["p_value"] < 0.05
    b = ST.bootstrap_diff(pairs, 2000)
    assert b["lo"] <= b["diff"] <= b["hi"] and abs(b["diff"] - 0.5) < 1e-9
    assert ST.kappa([True, False, True, False], [True, False, True, False]) == pytest.approx(1.0)
    assert ST.beta_posterior(9, 1)["mean"] == pytest.approx(10 / 12)
    assert ST.brier([1.0, 0.0], [True, True]) == 0.5


def test_judge_rules():
    with pytest.raises(ValueError, match="same family"):
        check_pair("qwen35-9b", "qwen35-4b")
    check_pair("gpt-oss-20b", "qwen35-4b")
    assert _json('blah {"model_pass": true} end') == {"model_pass": True}


def test_report_end_to_end(runs, monkeypatch):
    import alea.eval.report as RP

    monkeypatch.setattr(RP, "RUNS", runs)
    monkeypatch.setattr(RP, "REPORTS", runs / "reports")
    cfg = model_config("mock")
    for s in ("s1", "s4"):
        script = []
        for _ in range(4):
            if s == "s4":
                script += [
                    {
                        "tool_calls": [
                            tool_call("make_rv", {"values": [-1, 1], "probs": ["2/3", "1/3"]})
                        ]
                    },
                    {"tool_calls": [tool_call("variance", {"rv_id": "rv_1"}, 1)]},
                ]
            script.append({"content": final_text(value="8/9")})
        R.run(
            "mock",
            s,
            "dev",
            "smoke",
            "e2e",
            limit=4,
            adapter=MockAdapter(cfg, script),
            echo=lambda *_: None,
        )
    rows, _ = RP.load_rows("e2e")
    g = [r for r in rows if r["problem_id"] == "ch4-game-variance-c032"]
    assert {r["setting"]: r["correct"] for r in g} == {"s1": True, "s4": True}
    path = RP.write_report("e2e")
    text = path.read_text()
    assert (
        "| mock | s4 |" in text
        and "S4 vs S1" in text
        and (path.parent / "family_heatmap.png").exists()
    )


def test_grade_row_fields():
    rec = {
        "model": "m",
        "setting": "s3",
        "status": "answered",
        "final": fin("8/9"),
        "tool_calls": [],
        "config": {"setting": {"tools": True}},
    }
    g = grade(P, rec)
    assert g["correct_raw"] and not g["provenance_ok"] and not g["correct"]
