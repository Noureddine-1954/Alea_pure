"""Benchmark: families, independent keys, split rules, linter, side sets."""

import ast
from pathlib import Path

import numpy as np
import pytest
import yaml

from alea import ROOT
from alea.bench.families import generate, load
from alea.bench.keys import KEYS, agrees, exact
from alea.bench.keys_check import check_problem
from alea.bench.schema import lint
from alea.bench.side import load_side
from alea.bench.sources import course_adapted
from alea.bench.split import assign, load_split, write_split

FAMS = load()


def test_keys_never_import_the_engine():
    for path in (ROOT / "src/alea/bench/keys").glob("*.py"):
        tree = ast.parse(path.read_text())
        mods = [n.module or "" for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)]
        mods += [a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names]
        assert not [
            m for m in mods if m.startswith(("alea.engine", "alea.tools", "alea.bench.families"))
        ], path


def test_at_least_40_families_each_with_key_and_check():
    assert len(FAMS) >= 40 and set(FAMS) == set(KEYS)
    assert {f.chapter for f in FAMS.values()} == {1, 2, 4, 5, 6}


@pytest.mark.parametrize("fid", sorted(FAMS))
def test_family_generates_5_clean_problems_with_confirmed_keys(fid):
    probs = generate(FAMS[fid], 5)
    assert len(probs) == 5
    for p in probs:
        assert lint(p) == []
        ok, msg = check_problem(p, n=200_000)
        assert ok, f"{p['id']}: {msg}"


def test_course_examples():
    # ch1-s28: 6*5*4 = 120 podiums; ch1-s15 style: 20 + 15 - 8 = 27; paper dice: Var(G) = 8/9
    assert KEYS["ch1-podium"][0]({"n": 6, "p": 3}) == "120"
    assert KEYS["ch1-incl-excl-2"][0]({"N": 27, "a": 20, "b": 15, "ab": 8}) == "0"
    assert KEYS["ch4-game-variance"][0]({"S": [5, 6], "win": 1, "bet": 1}) == "8/9"
    assert KEYS["ch4-game-expectation"][0]({"S": [5, 6], "win": 1, "bet": 1}) == "-1/3"


def test_check_rejects_a_wrong_key():
    p = generate(FAMS["ch5-binom-exact"], 1)[0]
    p["answer"]["value"] = "1/2"
    assert not check_problem(p, n=100_000)[0]
    assert agrees("1/3", exact(1 / 3)) and not agrees("1/3", exact(0.3))


def test_split_by_family_disjoint_and_stratified():
    parts = assign(FAMS)
    assert not set(parts["dev"]) & set(parts["test"])
    assert set(parts["dev"]) | set(parts["test"]) == set(FAMS)
    for ch in {f.chapter for f in FAMS.values()}:
        ids = [f.id for f in FAMS.values() if f.chapter == ch]
        dev = [i for i in ids if i in parts["dev"]]
        assert 0 < len(dev) < len(ids)
    assert yaml.safe_load((ROOT / "bench/v1/split.yaml").read_text())["dev"] == parts["dev"]


def test_test_split_only_via_env(tmp_path, monkeypatch):
    monkeypatch.delenv("ALEA_TEST_DIR", raising=False)
    with pytest.raises(RuntimeError, match="ALEA_TEST_DIR"):
        load_split("test")
    with pytest.raises(ValueError, match="outside the repository"):
        write_split(1, test_dir=str(ROOT / "bench" / "x"))


def test_dev_files_are_dev_families_only():
    dev = set(yaml.safe_load((ROOT / "bench/v1/split.yaml").read_text())["dev"])
    recs = load_split("dev")
    assert len(recs) >= 200 and {r["family"] for r in recs} <= dev
    assert sum(r["source"] == "course-adapted" for r in recs) >= 60


def test_course_adapted_keys_confirmed():
    for r in course_adapted():
        assert check_problem(r, n=200_000)[0], r["id"]


def test_side_sets_sizes_and_lint():
    sizes = {
        s: len(load_side(s))
        for s in ("clarification", "out_of_scope", "explanation", "figures", "chat")
    }
    assert sizes == {
        "clarification": 40,
        "out_of_scope": 20,
        "explanation": 40,
        "figures": 32,
        "chat": 20,
    }
    for r in load_side():
        assert lint(r) == [], r["id"]
    clar = load_side("clarification")
    assert sum(r["expected_status"] == "clarify" for r in clar) == 20


def test_side_twins_and_chat_keys_confirmed():
    for r in load_side("clarification"):
        if r["answer"]:
            assert check_problem({**r, "family": r["key_family"]}, n=200_000)[0], r["id"]
    for chat in load_side("chat"):
        for t in chat["turns"]:
            k = t["expect"].get("key")
            if k:
                assert KEYS[k["family"]][0](k["params"]) is not None


def test_lint_catches_errors():
    p = generate(FAMS["ch1-committee"], 1)[0]
    assert lint({**p, "gold_chunks": ["ch9-s1"]}) == [f"{p['id']}: unknown gold chunks ['ch9-s1']"]
    assert lint({**p, "answer": {"type": "integer", "value": "1/2"}}) == [
        f"{p['id']}: answer 1/2 is not an integer"
    ]
    assert lint({**p, "expected_status": "clarify"})[0].endswith(
        "answer must be given exactly when expected_status is answered"
    )
    assert "extra" in lint({**p, "foo": 1})[0].lower() or "Extra" in lint({**p, "foo": 1})[0]


def test_math_external_set():
    files = sorted((ROOT / "bench/v1/external/math").glob("*.yaml"))
    assert len(files) == 150
    for f in files[:20]:
        assert lint(yaml.safe_load(f.read_text())) == []


def test_mc_helper_is_unbiased():
    from alea.bench.keys import mc

    c = mc(lambda g, m: g.random(m) < 0.25, 100_000, np.random.default_rng(1))
    assert abs(c.estimate - 0.25) < 4 * c.se


def test_no_test_dir_inside_repo():
    assert not (Path(ROOT) / "bench" / "v1" / "test").exists()
