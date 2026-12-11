import re

import pytest

from alea import ROOT
from alea.rag.ingest import EXPECTED
from alea.rag.mdlint import lint, lint_formula, slide_ids

CLEAN = ROOT / "corpus" / "clean"


def text(c):
    return (CLEAN / f"ch{c}.md").read_text(encoding="utf-8")


def test_277_unique_sequential_ids():
    all_ids = []
    for c, n in EXPECTED.items():
        ids = slide_ids(text(c))
        assert ids == [f"ch{c}-s{k}" for k in range(1, n + 1)]
        all_ids += ids
    assert len(all_ids) == len(set(all_ids)) == 277


@pytest.mark.parametrize("c", list(EXPECTED))
def test_latex_lint(c):
    assert lint(text(c)) == []


def test_arrangements_slide():
    t = text(1)
    s31 = t.split("## [ch1-s31]")[1].split("## [")[0]
    assert re.search(r"\\mathcal\{A\}_n\^p = \\frac\{n!\}\{\(n-p\)!\}", s31)


def test_linter_catches_errors():
    assert lint_formula(r"\frac{a}{b") == ["unbalanced '{'"]
    assert lint_formula(r"\left( x") == ["\\left/\\right mismatch"]
    assert lint_formula(r"\begin{cases} x") == ["\\begin/\\end mismatch"]
    assert lint("odd $x") == ["odd number of inline '$'"]
