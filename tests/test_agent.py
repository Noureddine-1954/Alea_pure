"""Agent loop with a scripted adapter: tools, retries, caps, clarify, final block, traces."""

import json

import pytest

from alea.agent.adapters.mock import MockAdapter, final_text, tool_call
from alea.agent.config import model_config, prompt, setting_config
from alea.agent.final import parse_final
from alea.agent.loop import build_messages, solve, tool_defs, tool_groups

DICE = "On lance un dé équilibré. On mise 1 : on gagne 1 si 5 ou 6, sinon on perd la mise. Variance du gain G ?"


def run(script, setting="s4", tmp_path=None, **kw):
    cfg = model_config("mock")
    return solve(DICE, cfg, setting, "fr", adapter=MockAdapter(cfg, script), fig_dir=tmp_path, **kw)


def test_dice_s4_with_tools(tmp_path):
    script = [
        {
            "tool_calls": [
                tool_call("make_rv", {"values": [-1, 1], "probs": ["2/3", "1/3"], "name": "G"})
            ]
        },
        {"tool_calls": [tool_call("variance", {"rv_id": "rv_1"}, 1)]},
        {"content": final_text(value="8/9", sources=["ch4-s22"])},
    ]
    rec = run(script, tmp_path=tmp_path, trace_path=tmp_path / "t.jsonl")
    assert rec["status"] == "answered" and rec["final"]["answer"]["value"] == "8/9"
    assert [c["result"].get("exact") for c in rec["tool_calls"]] == ["2", "8/9"]
    assert len(rec["retrieved"]) == 5 and rec["commit"] and rec["seed"] == 0
    saved = json.loads((tmp_path / "t.jsonl").read_text())
    assert saved["config"]["setting"]["name"] == "s4" and saved["tokens"]["prompt"] > 0


def test_invalid_call_is_retried_and_logged(tmp_path):
    script = [
        {"tool_calls": [tool_call("make_rv", {"values": [1, 2], "probs": ["1/2", "1/3"]})]},
        {"tool_calls": [tool_call("make_rv", {"values": [1, 2], "probs": ["1/2", "1/2"]}, 1)]},
        {"content": final_text(value="3/2")},
    ]
    rec = run(script, "s3", tmp_path)
    assert rec["status"] == "answered"
    assert (
        rec["tool_calls"][0]["is_error"]
        and rec["tool_calls"][0]["result"]["error"] == "probs sum to 5/6, expected 1"
    )
    tool_msgs = [m for m in rec["messages"] if m["role"] == "tool"]
    assert '"is_error": true' in tool_msgs[0]["content"]


def test_retry_cap_ends_with_error(tmp_path):
    bad = {"values": [1], "probs": [2]}
    rec = run([{"tool_calls": [tool_call("make_rv", bad, i)]} for i in range(3)], "s3", tmp_path)
    assert (
        rec["status"] == "error"
        and rec["error"] == "make_rv rejected 3 times in a row (retry cap 2)"
    )


def test_tool_call_cap(tmp_path):
    rec = run(
        [{"tool_calls": [tool_call("factorial", {"n": 3}, i)]} for i in range(13)], "s3", tmp_path
    )
    assert (
        rec["status"] == "error"
        and rec["error"] == "tool call cap (12) reached"
        and len(rec["tool_calls"]) == 12
    )


def test_clarify_biased_die(tmp_path):
    q = "Quelles sont les probabilités de chaque face ?"
    rec = run([{"content": final_text("clarify", clarify_question=q)}], "s4", tmp_path)
    assert (
        rec["status"] == "clarify"
        and rec["final"]["clarify_question"] == q
        and rec["tool_calls"] == []
    )


def test_missing_block_gets_one_reminder_then_error(tmp_path):
    rec = run([{"content": "8/9"}, {"content": "toujours 8/9"}], "s1", tmp_path)
    assert rec["status"] == "error" and rec["error"] == "no parsable alea_final block"
    assert "alea_final" in rec["messages"][3]["content"]


def test_no_tools_in_s1_s2(tmp_path):
    rec = run([{"tool_calls": [tool_call("factorial", {"n": 3})]}], "s1", tmp_path)
    assert rec["error"] == "tool call in a setting without tools"


def test_settings_switches():
    expect = {"s1": (False, False), "s2": (True, False), "s3": (False, True), "s4": (True, True)}
    for name, (rag, tools) in expect.items():
        s = setting_config(name)
        assert (s["rag"], s["tools"], s["max_tool_calls"], s["max_retries"]) == (rag, tools, 12, 2)
        assert s.get("select_tools", False) == tools


def test_tool_groups_follow_keywords_accent_insensitive():
    base = ["counting", "spaces", "rules", "course"]
    assert tool_groups("Combien d'anagrammes de MAMMOUTH ?") == base
    assert tool_groups(DICE) == [*base, "discrete"]  # paper example: Var(G) = 8/9
    assert "laws_continuous" in tool_groups("X suit une loi NORMALE N(0, 1)")
    assert "continuous" in tool_groups("f est une densité sur [0, 1]")
    names = {d["function"]["name"] for d in tool_defs(True, False, tool_groups(DICE))}
    assert {"make_rv", "variance", "factorial"} <= names and "make_density" not in names


def test_select_tools_in_s3_s4_and_recorded(tmp_path):
    done = [{"content": final_text(value="8/9")}]
    assert run(done, "s4", tmp_path)["tool_groups"][-1] == "discrete"
    assert run(list(done), "s1", tmp_path)["tool_groups"] is None
    # chat follow-up keeps the groups of the earlier question
    hist = [
        {"role": "user", "content": "f est une densité"},
        {"role": "assistant", "content": "ok"},
    ]
    cfg = model_config("mock")
    rec = solve(
        "et sa moyenne ?", cfg, "s3", "fr", adapter=MockAdapter(cfg, list(done)), history=hist
    )
    assert "continuous" in rec["tool_groups"]


def test_rag_context_identical_in_s2_and_s4():
    chunks = [{"id": "ch5-s11", "title": "Loi Binomiale", "text": "..."}]
    s2 = build_messages("q", setting_config("s2"), "fr", chunks)[1]["content"]
    s4 = build_messages("q", setting_config("s4"), "fr", chunks)[1]["content"]
    assert s2 == s4 and "[ch5-s11]" in s2


def test_prompts_exist_in_both_languages():
    for name in ("core", "tools", "rag"):
        for lang in ("fr", "en"):
            assert prompt(name, lang)
    assert "alea_final" in prompt("core", "en")


@pytest.mark.parametrize(
    ("text", "err"),
    [
        ("", "empty answer"),
        ("no block", "no parsable alea_final block"),
        (
            '{"alea_final": {"status": "maybe"}}',
            "status must be one of ['abstain', 'answered', 'clarify']",
        ),
        (
            '{"alea_final": {"status": "answered", "answer": {"type": "float", "value": "1"}}}',
            "answered needs answer {type, value} with a known type",
        ),
        ('{"alea_final": {"status": "clarify"}}', "clarify needs a clarify_question"),
    ],
)
def test_parse_final_errors(text, err):
    assert parse_final(text) == (None, err)


def test_parse_final_takes_last_block():
    t = final_text(value="1/2") + "\n" + final_text(value="1/3")
    assert parse_final(t)[0]["answer"]["value"] == "1/3"


def test_unknown_model_config():
    with pytest.raises(FileNotFoundError, match="no config nope.yaml"):
        model_config("nope")


def test_solve_streams_events_in_order(tmp_path):
    script = [
        {"tool_calls": [tool_call("factorial", {"n": 3})]},
        {"content": final_text(value="6")},
    ]
    events = []
    rec = run(script, "s3", tmp_path, on_event=lambda k, d: events.append((k, d)))
    kinds = [k for k, _ in events]
    assert kinds[:3] == ["turn", "tool", "turn"] and set(kinds[3:]) == {"text"}
    assert events[1][1]["result"]["exact"] == "6"  # ch1-s28 style: 3! = 6
    assert "".join(d for k, d in events if k == "text") == rec["answer_text"]


def test_openai_compat_stream_assembles_text_and_tool_calls():
    from types import SimpleNamespace as NS

    from alea.agent.adapters.openai_compat import OpenAICompat

    def chunk(content=None, tool=None, finish=None, usage=None):
        delta = NS(content=content, tool_calls=[tool] if tool else None)
        return NS(choices=[NS(delta=delta, finish_reason=finish)] if not usage else [], usage=usage)

    fn = lambda name, args: NS(name=name, arguments=args)  # noqa: E731
    chunks = [
        chunk("Cal"),
        chunk("cul."),
        chunk(tool=NS(index=0, id="c1", function=fn("arrangements", '{"n": 6, '))),
        chunk(tool=NS(index=0, id=None, function=fn(None, '"p": 3}')), finish="tool_calls"),
        chunk(usage=NS(prompt_tokens=11, completion_tokens=7)),
    ]
    seen = {}

    def create(**kw):
        seen.update(kw)
        return iter(chunks)

    client = NS(chat=NS(completions=NS(create=create)))
    a = OpenAICompat({"base_url": "http://x", "model": "m"}, client=client)
    deltas = []
    r = a.chat([{"role": "user", "content": "q"}], [{"type": "function"}], on_text=deltas.append)
    assert deltas == ["Cal", "cul."] and seen["stream"] is True
    assert r["message"]["content"] == "Calcul."
    call = r["message"]["tool_calls"][0]
    assert call["id"] == "c1" and call["function"] == {
        "name": "arrangements",
        "arguments": '{"n": 6, "p": 3}',
    }
    assert r["usage"] == {"prompt": 11, "completion": 7} and r["finish_reason"] == "tool_calls"
