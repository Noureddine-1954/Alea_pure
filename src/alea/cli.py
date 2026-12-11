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


@bench_app.command("lint")
def bench_lint(split: str = "dev"):
    """Lint every problem file of a split (dev by default)."""
    from alea.bench.schema import lint
    from alea.bench.side import load_side
    from alea.bench.split import load_split

    recs = load_split(split) + (load_side() if split == "dev" else [])
    errs = [e for r in recs for e in lint(r)]
    for e in errs:
        typer.echo(e)
    typer.echo(f"{len(recs)} problems, {len(errs)} lint errors")
    if errs:
        raise typer.Exit(1)


@bench_app.command("keys")
def bench_keys(
    check: bool = typer.Option(False, help="Confirm keys by brute force / Monte Carlo"),
    n: int = 10**6,
    per_family: int = 5,
):
    """Generate problems of every family (in memory) and confirm each key against its check."""
    from alea.bench.families import generate, load
    from alea.bench.keys_check import check_problem

    fams = load()
    total = bad = 0
    for f in fams.values():
        for p in generate(f, per_family):
            total += 1
            if check:
                ok, msg = check_problem(p, n=n)
                if not ok:
                    bad += 1
                    typer.echo(f"FAIL {p['id']}: {msg}")
    typer.echo(
        f"{len(fams)} families, {total} keys"
        + (f", {bad} disagree with their check (n={n})" if check else "")
    )
    if bad:
        raise typer.Exit(1)


@bench_app.command("split")
def bench_split(per_family: int = 5):
    """Write dev problems to bench/v1/dev and, only if $ALEA_TEST_DIR is set, test problems there."""
    from alea.bench.split import write_split

    c = write_split(per_family)
    typer.echo(
        f"dev: {c['dev']} problems in bench/v1/dev; test: {c['test']} problems"
        + ("" if c["test"] else " (ALEA_TEST_DIR not set: none written)")
    )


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


def _show(rec: dict, verbose: bool) -> None:
    if verbose:
        for c in rec["tool_calls"]:
            mark = "ERR" if c["is_error"] else "ok "
            out = (
                c["result"].get("error")
                or c["result"].get("exact")
                or c["result"].get("caption", "")
            )
            typer.echo(f"  [{mark}] {c['name']}({c['arguments']}) -> {out}")
    typer.echo(rec["answer_text"])
    typer.echo(
        f"\nstatus={rec['status']} tools={len(rec['tool_calls'])} tokens={rec['tokens']} time={rec['seconds']}s"
        + (f" error={rec['error']}" if rec["error"] else "")
    )


@app.command()
def solve(
    problem: str,
    model: str = "qwen35-4b",
    setting: str = "s4",
    lang: str = "fr",
    trace: str = typer.Option("runs/solve/traces.jsonl", help="JSONL file to append the trace to"),
    verbose: bool = typer.Option(True, help="Print tool calls"),
):
    """Solve one problem and print the answer (the trace goes to a JSONL file)."""
    from pathlib import Path

    from alea.agent.loop import solve as run

    _show(
        run(
            problem,
            model,
            setting,
            lang,
            trace_path=Path(trace),
            fig_dir=Path(trace).parent / "figures",
        ),
        verbose,
    )


@app.command()
def chat(
    model: str = "qwen35-4b",
    setting: str = "s4",
    lang: str = "fr",
    trace: str = "runs/chat/traces.jsonl",
):
    """Interactive chat in the terminal (empty line or Ctrl-D to quit)."""
    from pathlib import Path

    from alea.agent.config import model_config
    from alea.agent.loop import make_adapter
    from alea.agent.loop import solve as run
    from alea.tools import Context

    adapter = make_adapter(model_config(model))
    ctx = Context(lang=lang, fig_dir=Path(trace).parent / "figures")
    history: list[dict] = []
    while True:
        try:
            q = input("> ").strip()
        except EOFError:
            break
        if not q:
            break
        rec = run(
            q,
            model,
            setting,
            lang,
            adapter=adapter,
            trace_path=Path(trace),
            history=history,
            ctx=ctx,
        )
        _show(rec, True)
        history += [
            {"role": "user", "content": q},
            {"role": "assistant", "content": rec["answer_text"]},
        ]


if __name__ == "__main__":
    app()
