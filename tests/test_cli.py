from typer.testing import CliRunner

from alea.cli import app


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
