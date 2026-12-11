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


@eval_app.command("run")
def eval_run(
    model: str = "qwen35-4b",
    setting: str = "s4",
    split: str = "dev",
    subset: str = typer.Option(None, help="smoke or dev120 (bench/v1/subsets.yaml)"),
    run_id: str = "dev",
    shard: str = typer.Option(None, help="k/n: this machine runs every n-th problem"),
    workers: int = typer.Option(1, help="parallel requests (llama-server slots)"),
    limit: int = typer.Option(None, help="run at most this many problems"),
):
    """Run (or resume) one model x setting over a split; skips problems already done."""
    from alea.eval.runner import run

    r = run(model, setting, split, subset, run_id, shard or None, workers, limit, echo=typer.echo)
    typer.echo(f"wrote {r['path']} ({r['ran']} new, {r['non_error']} without error)")


@eval_app.command("subsets")
def eval_subsets():
    """(Re)write bench/v1/subsets.yaml (smoke 20, dev120)."""
    from alea.eval.subsets import write

    s = write()
    typer.echo(", ".join(f"{k}: {len(v)}" for k, v in s.items()))


@eval_app.command("merge")
def eval_merge(run_id: str, allow_dirty: bool = False):
    """Merge shards; fails if shards differ in model file hash or commit."""
    from alea.eval.merge import merge

    typer.echo(f"merged into {merge(run_id, allow_dirty)}")


@eval_app.command("report")
def eval_report(run_id: str):
    """Write reports/<run-id>/report.md."""
    from alea.eval.report import write_report

    typer.echo(f"wrote {write_report(run_id)}")


@eval_app.command("judge")
def eval_judge(run_id: str, judge_model: str = "gpt-oss-20b", limit: int = typer.Option(None)):
    """Judge interpretations (core problems) and rubrics (explanation/figures) of a run with a different-family model."""
    import json

    from alea.agent.config import model_config
    from alea.agent.loop import make_adapter
    from alea.bench.side import load_side
    from alea.bench.split import load_split
    from alea.eval import judge as JG
    from alea.eval.runner import RUNS

    probs = {p["id"]: p for p in load_split("dev") + load_side()}
    adapter = make_adapter(model_config(judge_model))
    out = RUNS / run_id / f"judge-{judge_model}.jsonl"
    done = {json.loads(x)["key"] for x in out.read_text().splitlines()} if out.exists() else set()
    n = 0
    with out.open("a", encoding="utf-8") as f:
        for path in sorted((RUNS / run_id).glob("*/*/shard-*.jsonl")):
            for line in path.read_text(encoding="utf-8").splitlines():
                rec = json.loads(line)
                key = f"{rec['model']}/{rec['setting']}/{rec['problem_id']}"
                p = probs.get(rec["problem_id"])
                if key in done or p is None or (limit and n >= limit):
                    continue
                JG.check_pair(judge_model, rec["model"])
                kind = (
                    "rubric"
                    if p["family"] in ("side-explanation", "side-figures")
                    else "interpretation"
                )
                prompt = (
                    JG.rubric_prompt(p, rec)
                    if kind == "rubric"
                    else JG.interpretation_prompt(p, rec)
                )
                res = JG.judge_one(adapter, prompt)
                f.write(
                    json.dumps(
                        {"key": key, "kind": kind, "judge": judge_model, **res}, ensure_ascii=False
                    )
                    + "\n"
                )
                n += 1
    typer.echo(f"judged {n} new items into {out}")


@eval_app.command("taxonomy")
def eval_taxonomy(
    run_id: str,
    judge_model: str = typer.Option(None, help="use this judge file for wrong-model vs arithmetic"),
):
    """Error taxonomy of failures: reports/<run>/errors.csv (auto category + empty human column) and counts."""
    import json

    from alea.eval import taxonomy
    from alea.eval.report import REPORTS, load_rows
    from alea.eval.runner import RUNS

    rows, recs = load_rows(run_id)
    judges = {}
    jf = RUNS / run_id / f"judge-{judge_model}.jsonl" if judge_model else None
    if jf and jf.exists():
        judges = {(j := json.loads(x))["key"]: j for x in jf.read_text().splitlines()}
    out = REPORTS / run_id / "errors.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    for (m, s, cat), n in sorted(taxonomy.write(rows, recs, out, judges).items()):
        typer.echo(f"{m}/{s}: {cat}: {n}")
    typer.echo(f"wrote {out}")


@eval_app.command("abstention")
def eval_abstention(run_id: str, loss_wrong: float = 1.0, loss_abstain: float = 0.3):
    """Held-out Beta(1,1) success predictions, Brier score, and the effect of the abstention rule (dev only)."""
    from alea.eval.abstention import evaluate
    from alea.eval.report import load_rows

    rows, _ = load_rows(run_id)
    for k, v in evaluate(rows, loss_wrong, loss_abstain).items():
        typer.echo(f"{k}: {v}")


@app.command()
def export(trace: str, index: int = -1, out: str = "runs/export/solution.pdf"):
    """Export one solution of a trace JSONL (default: the last one) as a PDF."""
    import json
    from pathlib import Path

    from alea.export import to_pdf

    lines = [x for x in Path(trace).read_text(encoding="utf-8").splitlines() if x.strip()]
    typer.echo(f"wrote {to_pdf(json.loads(lines[index]), out)}")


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
