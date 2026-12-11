"""M8 UI logic, M9 taxonomy/abstention, M11 router, search_course in the UI, PDF export."""

import importlib.util

import pymupdf

from alea import ROOT
from alea.agent.adapters.mock import MockAdapter, final_text, tool_call
from alea.agent.adapters.router import RouterAdapter, route
from alea.agent.config import model_config
from alea.eval.abstention import evaluate
from alea.eval.taxonomy import classify
from alea.export import to_pdf
from alea.ui import Session, chat_messages, trace_markdown, visible_text


def _session(tmp_path, script, lang="fr"):
    s = Session(model="mock", setting="s4", lang=lang, trace_path=tmp_path / "t.jsonl")
    s.adapter = MockAdapter(model_config("mock"), script)
    return s


def test_session_explain_solve_plot_followup(tmp_path):
    script = [
        {
            "content": final_text(
                "answered",
                "binomial",
                "text",
                text="La loi binomiale compte les succès de n épreuves de Bernoulli.",
            )
        },
        {
            "tool_calls": [
                tool_call(
                    "law_prob",
                    {"law": "binomial", "params": {"n": 10, "p": "1/4"}, "op": ">=", "k": 3},
                )
            ]
        },
        {"content": final_text(value="0.474407", typ="real", text="P(X ≥ 3) ≈ 0,4744")},
        {
            "tool_calls": [
                tool_call(
                    "plot_distribution",
                    {"law": "binomial", "params": {"n": 10, "p": "1/4"}, "shade": [3, 10]},
                )
            ]
        },
        {"content": final_text("answered", "figure", "text", text="Voici le diagramme.")},
        {"content": final_text(value="5/2", text="E(X) = np = 5/2")},
    ]
    s = _session(tmp_path, script)
    assert s.ask("Explique la loi binomiale.")["status"] == "answered"
    r = s.ask("QCM de 10 questions à 4 choix : P(au moins 3 bonnes) ?")
    assert (
        r["tool_calls"][0]["result"]["exact"].startswith("1 - ")
        or r["tool_calls"][0]["result"]["decimal"] == "0.474407"
    )
    r = s.ask("Trace sa loi.")
    msgs = chat_messages(r)
    assert msgs[0]["content"] == "Voici le diagramme." and msgs[1]["content"]["path"].endswith(
        ".png"
    )
    r = s.ask("Et son espérance ?")
    assert len(s.history) == 8 and r["final"]["answer"]["value"] == "5/2"
    md = trace_markdown(r, "fr")
    assert "**Statut**: `answered`" in md and "Sources" in md
    assert (tmp_path / "t.jsonl").read_text().count("\n") == 4


def test_search_course_offered_in_ui_only(tmp_path):
    s = _session(
        tmp_path,
        [
            {"tool_calls": [tool_call("search_course", {"query": "loi binomiale", "k": 2})]},
            {"content": final_text()},
        ],
    )
    rec = s.ask("cours ?", search=lambda q, k: [{"id": "ch5-s11", "text": "..."}][:k])
    assert not rec["tool_calls"][0]["is_error"]
    s2 = _session(
        tmp_path,
        [{"tool_calls": [tool_call("search_course", {"query": "x"})]}, {"content": final_text()}],
    )
    rec2 = s2.ask("cours ?")  # no search function: the experiment path
    assert (
        rec2["tool_calls"][0]["result"]["error"]
        == "tool 'search_course' is not available in this setting"
    )


def test_visible_text_strips_final_block():
    assert visible_text("Réponse.\n```json\n" + '{"alea_final": {}}' + "\n```") == "Réponse."
    assert visible_text("pas de bloc") == "pas de bloc"


def test_gradio_app_builds():
    spec = importlib.util.spec_from_file_location("chat_app", ROOT / "apps/chat/app.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.build() is not None and "qwen35-4b" in mod.MODELS


def test_router():
    assert route("Explique la loi de Poisson") == "chat"
    assert route("Calcule P(X = 3) pour B(10, 1/4)") == "solve"
    small, big = MockAdapter({}, [{"content": "s"}] * 3), MockAdapter({}, [{"content": "b"}] * 3)
    r = RouterAdapter(
        {"chat_model": "a", "solve_model": "b"}, make=lambda n: small if n == "a" else big
    )
    assert (
        r.chat([{"role": "user", "content": "Pourquoi V(X) >= 0 ?"}], None)["message"]["content"]
        == "s"
    )
    assert (
        r.chat([{"role": "user", "content": "P(X = 2) avec n = 5"}], None)["message"]["content"]
        == "b"
    )
    assert (
        r.chat([{"role": "user", "content": "x"}, {"role": "tool", "content": "{}"}], None)[
            "message"
        ]["content"]
        == "b"
    )


def test_pdf_export(tmp_path):
    s = _session(
        tmp_path,
        [
            {
                "tool_calls": [
                    tool_call(
                        "plot_distribution", {"law": "binomial", "params": {"n": 4, "p": "1/2"}}
                    )
                ]
            },
            {
                "content": final_text(
                    value="1/2", text="**Résultat** : $P = 1/2$\n\n- étape 1\n- étape 2"
                )
            },
        ],
    )
    rec = s.ask("Trace B(4, 1/2)")
    pdf = to_pdf(rec, tmp_path / "out.pdf")
    doc = pymupdf.open(pdf)
    text = "".join(p.get_text() for p in doc)
    assert "Trace B(4, 1/2)" in text and "Résultat" in text and len(doc[0].get_images()) == 1


def test_taxonomy_and_abstention():
    base = {
        "cap_hit": False,
        "tool_errors": 0,
        "expected_status": "answered",
        "required_tools": ["law_prob"],
    }
    s4 = {
        "config": {"setting": {"tools": True}},
        "tool_calls": [],
        "status": "answered",
        "final": {"status": "answered"},
    }
    assert (
        classify(
            base, {**s4, "status": "error", "final": None, "error": "no parsable alea_final block"}
        )
        == "format"
    )
    assert classify({**base, "cap_hit": True}, s4) == "tool misuse"
    assert classify(base, s4) == "wrong tool"
    assert classify(base, {**s4, "status": "clarify"}) == "misread problem"
    j = {"parsed": {"model_pass": False}}
    ok_call = {**s4, "tool_calls": [{"name": "law_prob", "is_error": False}]}
    assert classify(base, ok_call, j) == "wrong model"
    rows = [
        {
            "model": "m",
            "setting": "s4",
            "chapter": 5,
            "family": f"f{i % 4}",
            "expected_status": "answered",
            "correct": i % 5 != 0,
        }
        for i in range(40)
    ]
    ev = evaluate(rows)
    assert ev["n"] == 40 and 0 <= ev["brier_heldout"] <= 1 and ev["threshold_p"] == 0.7
