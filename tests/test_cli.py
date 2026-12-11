from typer.testing import CliRunner

from alea.cli import _chat_body, app
from alea.ui import visible_text


def test_chat_body_prefers_prose_then_parsed_answer():
    prose = {
        "answer_text": 'Reasoning.\n```json\n{"alea_final": {}}\n```',
        "final": {},
        "error": None,
    }
    assert _chat_body(prose, visible_text) == "Reasoning."
    json_only = {
        "answer_text": '```json\n{"alea_final": {}}\n```',
        "final": {"status": "answered", "answer": {"value": "1/3"}, "assumptions": ["fair die"]},
        "error": None,
    }
    assert _chat_body(json_only, visible_text) == "**1/3**  _(assumes fair die)_"
    int_val = {
        "answer_text": "",
        "final": {"status": "answered", "answer": {"value": "2/1"}},
        "error": None,
    }
    assert _chat_body(int_val, visible_text) == "**2**"
    abstain = {"answer_text": "", "final": {"status": "abstain"}, "error": None}
    assert "probability problems" in _chat_body(abstain, visible_text)


def test_help_lists_subcommands():
    out = CliRunner().invoke(app, ["--help"]).output
    for cmd in ["solve", "chat", "corpus", "bench", "eval", "tools"]:
        assert cmd in out


def test_tools_list_and_call():
    r = CliRunner()
    out = r.invoke(app, ["tools", "list"]).output
    assert "law_prob" in out and "search_course" in out
    out = r.invoke(
        app, ["tools", "call", "arrangements", '{"n": 6, "p": 3}', "--lang", "en"]
    ).output
    assert '"exact": "120"' in out
    assert '"type": "function"' in r.invoke(app, ["tools", "list", "--schema"]).output
