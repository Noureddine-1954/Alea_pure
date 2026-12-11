"""M8 UI logic, M9 taxonomy/abstention, M11 router, search_course in the UI, PDF export."""

import importlib.util

import pymupdf
import pytest

from alea import ROOT
from alea.agent.adapters.mock import MockAdapter, final_text, tool_call
from alea.agent.adapters.router import RouterAdapter, route
from alea.agent.config import model_config
from alea.eval.abstention import evaluate
from alea.eval.taxonomy import classify
from alea.export import to_pdf
from alea.ui import Session, available, chat_messages, trace_markdown, visible_text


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
    gpt_oss = 'Réponse.\n\n```json\n{\n  "alea_final": {"status": "answered"}\n}\n```'
    assert visible_text(gpt_oss) == "Réponse."


def _server():
    spec = importlib.util.spec_from_file_location("chat_server", ROOT / "apps/chat/server.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_web_server_options_ask_and_errors(tmp_path, monkeypatch):
    import json
    import threading
    import urllib.error
    import urllib.request
    from http.server import ThreadingHTTPServer

    srv = _server()
    monkeypatch.setitem(srv.CHOICES, "mock", ("Test", "Test"))
    monkeypatch.setattr(srv, "TRACE", tmp_path / "t.jsonl")
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), srv.Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_port}"

    def post(path, body):
        req = urllib.request.Request(base + path, json.dumps(body).encode(), method="POST")
        return json.load(urllib.request.urlopen(req))

    try:
        assert b"<title>ALEA</title>" in urllib.request.urlopen(base + "/").read()
        opts = json.load(urllib.request.urlopen(base + "/api/options"))
        assert "mock" in [m["id"] for m in opts["models"]] and opts["settings"][0]["id"] == "s4"
        r = post(
            "/api/ask", {"sid": "t", "message": "q", "model": "mock", "setting": "s1", "lang": "fr"}
        )
        assert "mock model" in r["html"] and r["turn"] == 0 and r["tools"] == []
        bad = {"sid": "t", "message": "q", "model": "nope", "setting": "s1", "lang": "fr"}
        with pytest.raises(urllib.error.HTTPError) as e:
            post("/api/ask", bad)
        assert e.value.code == 400
        with pytest.raises(urllib.error.HTTPError) as e:
            urllib.request.urlopen(base + "/figures/..%2f..%2f.env")
        assert e.value.code == 404
    finally:
        httpd.shutdown()


def test_web_render_math_and_markdown():
    html = _server().render("**Var** : $\\frac{8}{9}$\n$$V(G) = 1 - \\frac{1}{9}$$")
    assert '<strong>Var</strong> : <span class="math">8/9</span>' in html
    assert '<div class="math">V(G) = 1 - 1/9</div>' in html  # paper example: Var(G) = 8/9


def test_available_needs_key_or_model_file(monkeypatch, tmp_path):
    monkeypatch.setenv("GROQ_API_KEY", "")
    assert not available("groq-qwen3.8-27b")
    monkeypatch.setenv("GROQ_API_KEY", "x")
    assert available("groq-qwen3.8-27b") and available("online-local")
    monkeypatch.setenv("LLAMA_DIR", str(tmp_path))  # no llama-server binary there
    assert not available("qwen35-4b-chat") and available("mock")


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


class _Boom:
    def chat(self, messages, tools):
        raise RuntimeError("429 rate limit")


def _fallback(primary, started, slept=None):
    from alea.agent.adapters.fallback import FallbackAdapter

    local = MockAdapter({}, [{"content": "local"}] * 3)
    cfgs = {"on": {"name": "on"}, "loc": {"name": "loc", "base_url": "http://127.0.0.1:8080/v1"}}

    def make(c):
        if c["name"] == "loc":
            return local
        if primary is None:
            raise RuntimeError("GROQ_API_KEY is not set")
        return primary

    return FallbackAdapter(
        {"primary": "on", "backup": "loc"},
        make=make,
        load=cfgs.get,
        start=started.append,
        sleep=(slept if slept is not None else []).append,
    )


def test_fallback_prefers_online_and_never_starts_local():
    started = []
    a = _fallback(MockAdapter({}, [{"content": "online"}]), started)
    assert a.chat([{"role": "user", "content": "q"}], None)["message"]["content"] == "online"
    assert a.last_used == "on" and started == []


def test_fallback_goes_local_on_error_and_stays_during_cooldown():
    started, boom = [], _Boom()
    a = _fallback(boom, started)
    assert a.chat([{"role": "user", "content": "q"}], None)["message"]["content"] == "local"
    assert a.last_used == "loc" and "429" in a.last_error
    boom.chat = None  # within the cooldown the primary must not be called again
    a.chat([{"role": "user", "content": "q2"}], None)
    assert [c["name"] for c in started] == ["loc"]  # server started once, on first need


def test_fallback_without_key_is_local_only():
    a = _fallback(None, [])
    assert a.primary is None and "GROQ_API_KEY" in a.last_error
    assert a.chat([{"role": "user", "content": "q"}], None)["message"]["content"] == "local"


def test_online_local_config_builds_lazily():
    from alea.agent.adapters.fallback import FallbackAdapter
    from alea.agent.loop import make_adapter

    a = make_adapter(model_config("online-local"))
    assert isinstance(a, FallbackAdapter) and a._backup is None  # no local server touched yet


def test_fallback_waits_out_a_short_rate_limit():
    class Limited:  # Groq per-minute limit: 429 with retry-after 6 s, then fine
        def __init__(self):
            self.calls = 0

        def chat(self, messages, tools):
            self.calls += 1
            if self.calls == 1:
                e = RuntimeError("429")
                e.response = type("R", (), {"headers": {"retry-after": "6"}})()
                raise e
            return {"message": {"role": "assistant", "content": "online"}}

    started, slept = [], []
    a = _fallback(Limited(), started, slept)
    assert a.chat([{"role": "user", "content": "q"}], None)["message"]["content"] == "online"
    assert slept == [6.0] and started == [] and a.last_used == "on"


def test_streaming_text_never_shows_the_final_block():
    from alea.ui import streaming_text

    assert streaming_text("Réponse : 8/9.\n```") == "Réponse : 8/9."
    assert streaming_text('Réponse : 8/9.\n```json\n{\n  "alea_') == "Réponse : 8/9."
    assert streaming_text("Réponse.\n{") == "Réponse."
    assert streaming_text("Soit $P(\\{5,6\\})$ = 1/3") == "Soit $P(\\{5,6\\})$ = 1/3"


def test_fallback_does_not_switch_after_text_was_streamed():
    from alea.agent.adapters.fallback import FallbackAdapter

    class HalfThenBoom:
        def chat(self, messages, tools, on_text=None):
            on_text("Début de réponse")
            raise RuntimeError("connection reset")

    local = MockAdapter({}, [{"content": "local"}])
    cfgs = {"on": {"name": "on"}, "loc": {"name": "loc"}}
    a = FallbackAdapter(
        {"primary": "on", "backup": "loc"},
        make=lambda c: HalfThenBoom() if c["name"] == "on" else local,
        load=cfgs.get,
        start=lambda c: None,
    )
    seen = []
    with pytest.raises(RuntimeError):
        a.chat([{"role": "user", "content": "q"}], None, on_text=seen.append)
    assert seen == ["Début de réponse"]  # no second, different answer glued after it
