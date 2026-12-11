import time

from typer.testing import CliRunner

from alea.cli import app
from alea.rag.chunk import build_chunks
from alea.rag.evaluate import recall
from alea.rag.index import Index, default_index, expand, tokenize
from alea.rag.rank import balanced, standard


def test_chunks_have_metadata():
    cs = build_chunks()
    assert len({c.id for c in cs}) == len(cs)
    ids = {c.id: c for c in cs}
    assert ids["ch5-s11"].kind == "definition" and "binomiale" in ids["ch5-s11"].concepts
    assert "law_prob" in ids["ch5-s11"].related_tools
    assert ids["ch6-s28"].slides == [
        "ch6-s28",
        "ch6-s29",
        "ch6-s30",
    ]  # example merged with its continuation
    assert not any(c.title.startswith("Plan") for c in cs)
    kinds = {"definition", "property", "theorem", "example", "exercise", "remark", "table", "other"}
    assert {c.kind for c in cs} <= kinds


def test_tokenize_folds_accents_and_stems():
    assert tokenize("Espérance de la loi") == tokenize("esperance loi")
    assert "le" not in tokenize("le dé")


def test_expand_english():
    assert "loi binomiale" in expand("binomial distribution with at least 2")
    assert "au moins" in expand("at least")
    assert expand("loi de Poisson") == "loi de Poisson"


def test_index_fast_and_search():
    t = time.perf_counter()
    ix = Index(build_chunks())
    assert time.perf_counter() - t < 10
    assert standard(ix, "formule de Bayes")[0].id.startswith("ch2-s3")
    assert len(balanced(ix, "loi binomiale au moins")) == 5
    assert standard(ix, "le la de") == []


def test_balanced_guarantees_two_law_chunks():
    got = balanced(default_index(), "probability of at least 3 heads")
    assert sum(c.kind in {"definition", "table", "property", "theorem"} for c in got) >= 2


def test_recall_target():
    r = recall()
    assert max(v["concepts"] for v in r.values()) >= 0.7


def test_cli_search():
    out = CliRunner().invoke(app, ["corpus", "search", "loi binomiale au moins"]).output
    assert "[ch5-s" in out and len(out.strip().splitlines()) == 5
