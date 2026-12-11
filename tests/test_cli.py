from typer.testing import CliRunner

from alea.cli import app


def test_help_lists_subcommands():
    out = CliRunner().invoke(app, ["--help"]).output
    for cmd in ["solve", "chat", "corpus", "bench", "eval", "tools"]:
        assert cmd in out
