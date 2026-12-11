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


@corpus_app.command("index")
def corpus_index():
    """Chunk the clean Markdown, write corpus/index/chunks.jsonl and time the BM25 build."""
    import time

    from alea import ROOT
    from alea.rag.chunk import build_chunks, write_chunks
    from alea.rag.index import Index

    t = time.perf_counter()
    chunks = build_chunks()
    Index(chunks)
    write_chunks(chunks, ROOT / "corpus" / "index" / "chunks.jsonl")
    typer.echo(f"{len(chunks)} chunks indexed in {time.perf_counter() - t:.2f} s")


@corpus_app.command("search")
def corpus_search(query: str, k: int = 5, ranker: str = "balanced"):
    """Print the top-k course chunks for a query."""
    from alea.rag.index import default_index
    from alea.rag.rank import RANKERS

    for c in RANKERS[ranker](default_index(), query, k):
        typer.echo(f"[{c.id}] ({c.kind}) {c.title}: {c.text[:100].replace(chr(10), ' ')}")


@corpus_app.command("recall")
def corpus_recall(k: int = 5):
    """Recall@k of concepts per ranker on bench/v1/retrieval/queries.yaml."""
    from alea.rag.evaluate import recall

    for name, r in recall(k=k).items():
        typer.echo(f"{name:9} " + "  ".join(f"{m}@{k} = {v:.0%}" for m, v in r.items()))


@tools_app.command("list")
def tools_list(schema: bool = typer.Option(False, help="Print the OpenAI-style JSON definitions.")):
    """List the registered tools by group."""
    import json

    from alea.tools import TOOLS, openai_tools

    if schema:
        typer.echo(json.dumps(openai_tools(include_ui_only=True), indent=2, ensure_ascii=False))
        return
    for t in TOOLS.values():
        flag = " (UI only)" if t.ui_only else ""
        typer.echo(f"{t.group:16} {t.name:26} {t.description}{flag}")


@tools_app.command("call")
def tools_call(
    name: str, args: str = typer.Argument("{}", help="JSON arguments"), lang: str = "fr"
):
    """Call one tool with JSON arguments and print the JSON result."""
    import json

    from alea.tools import Context, call

    typer.echo(
        json.dumps(
            call(name, args, Context(lang=lang), allow_ui_only=True), indent=2, ensure_ascii=False
        )
    )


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
