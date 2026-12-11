"""Command line: alea chat | solve | eval | bench | corpus | tools."""

import typer

app = typer.Typer(help="ALEA probability tutor.", no_args_is_help=True)
corpus_app = typer.Typer(help="Course corpus: dedupe, render, index, search.", no_args_is_help=True)
bench_app = typer.Typer(help="Benchmark: lint, keys, split.", no_args_is_help=True)
eval_app = typer.Typer(help="Evaluation: run, merge, report.", no_args_is_help=True)
tools_app = typer.Typer(help="Tool layer: list and call tools.", no_args_is_help=True)
app.add_typer(corpus_app, name="corpus")
app.add_typer(bench_app, name="bench")
app.add_typer(eval_app, name="eval")
app.add_typer(tools_app, name="tools")


@corpus_app.command("dedupe")
def corpus_dedupe(render: bool = typer.Option(False, help="Also render kept slides to PNG.")):
    """Keep the last overlay build per slide; print slide counts per chapter."""
    from alea import ROOT
    from alea.rag.ingest import all_chapters, course_dir
    from alea.rag.ingest import render as render_slides

    for c, slides in all_chapters().items():
        typer.echo(f"ch{c}: {len(slides)} slides")
        if render:
            render_slides(course_dir() / f"Chapitre{c}.pdf", slides, ROOT / "corpus" / "images")


@app.command()
def solve(problem: str, model: str = "qwen35-4b", setting: str = "s4", lang: str = "fr"):
    """Solve one problem and print the answer."""
    raise typer.Exit("not implemented yet")


@app.command()
def chat(model: str = "qwen35-4b", setting: str = "s4", lang: str = "fr"):
    """Interactive chat in the terminal."""
    raise typer.Exit("not implemented yet")


if __name__ == "__main__":
    app()
