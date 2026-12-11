"""Command line: alea chat | solve | eval | bench | corpus | tools."""

import sys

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
    from alea.eval import judge as JG
    from alea.eval.runner import RUNS, problem_index

    problems: dict[str, dict[str, dict]] = {}
    adapter = make_adapter(model_config(judge_model))
    out = RUNS / run_id / f"judge-{judge_model}.jsonl"
    done = {json.loads(x)["key"] for x in out.read_text().splitlines()} if out.exists() else set()
    n = 0
    with out.open("a", encoding="utf-8") as f:
        for path in sorted((RUNS / run_id).glob("*/*/shard-*.jsonl")):
            for line in path.read_text(encoding="utf-8").splitlines():
                rec = json.loads(line)
                key = f"{rec['model']}/{rec['setting']}/{rec['problem_id']}"
                if key in done or (limit and n >= limit):
                    continue
                split = rec.get("split", "dev")
                if split not in problems:
                    problems[split] = problem_index(split)
                p = problems[split].get(rec["problem_id"])
                if p is None:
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


def _chat_body(rec: dict, visible_text) -> str:
    """Prose answer with the alea_final block stripped; fall back to the parsed result."""
    body = visible_text(rec["answer_text"])
    if body:
        return body
    final = rec.get("final") or {}
    if final.get("status") == "answered":
        val = str(final["answer"]["value"])
        if val.endswith("/1") and val[:-2].lstrip("-").isdigit():  # 2/1 -> 2
            val = val[:-2]
        extra = ", ".join(final.get("assumptions") or [])
        return f"**{val}**" + (f"  _(assumes {extra})_" if extra else "")
    if final.get("status") == "clarify":
        return final.get("clarify_question") or "Could you clarify?"
    if final.get("status") == "abstain":
        return "I only help with probability problems — what would you like to work on?"
    return rec.get("error") or "(no answer)"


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


CHAT_HELP = """  /model   change model     /mode    change mode       /lang    change language
  /new     new conversation /open    open the last figure
  /theme   dark ↔ light     /help    this list         /quit    leave (or Ctrl-D)
  paste several lines at once, or end a line with \\ to continue it"""


@app.command()
def chat(
    model: str = typer.Option(None, help="model config; asked in a menu when omitted"),
    setting: str = typer.Option(None, help="s1..s4; asked when omitted"),
    lang: str = typer.Option(None, help="fr or en; asked when omitted"),
    theme: str = typer.Option("dark", help="dark (orange) or light (blue)"),
    plain: bool = typer.Option(False, help="line mode instead of the full-screen app"),
    trace: str = "runs/chat/traces.jsonl",
):
    """Chat in the terminal: full-screen app on a terminal, line mode with --plain or in pipes."""
    import subprocess
    from pathlib import Path

    from alea import tui
    from alea.agent.adapters.fallback import exit_cleanly_on_signals
    from alea.ui import CHOICES, SETTINGS, Session, available, visible_text

    exit_cleanly_on_signals()
    tui.set_theme(theme)
    if tui._tty() and sys.stdin.isatty() and not plain:
        from alea.tui_app import run as run_app

        if not any(available(m) for m in CHOICES) and not model:
            raise typer.Exit("no model is set up: add GROQ_API_KEY to .env or run `make setup`")
        run_app(model, setting, lang, theme, trace)
        return
    typer.echo(tui.logo())
    models = [(m, *CHOICES[m][1].rstrip(")").split(" (")) for m in CHOICES if available(m)]
    if not models and not model:
        raise typer.Exit("no model is set up: add GROQ_API_KEY to .env or run `make setup`")
    modes = [(k, *v[1].split(", ")) if ", " in v[1] else (k, v[1], "") for k, v in SETTINGS.items()]
    langs = [("fr", "Français", ""), ("en", "English", "")]
    model = model or tui.select("Model", models, models[0][0])
    setting = setting or tui.select("Mode", modes, "s4")
    lang = lang or tui.select("Language", langs, "fr")
    tty = tui._tty()

    def header() -> None:
        if not tty:
            return
        typer.echo("\033[2J\033[H", nl=False)  # fresh screen: logo, then the conversation
        typer.echo(tui.logo())
        name = {m: f for m, f, _ in models}.get(model, model)
        mode = SETTINGS.get(setting, ("", setting))[1].split(",")[0]
        chosen = " · ".join([name, mode, dict((k, f) for k, f, _ in langs)[lang]])
        typer.echo(f"  {tui.color('●', tui.ACCENT)} {chosen}")
        typer.echo(tui.color("  ask a question · /help for commands · Ctrl-D to quit", tui.DIM))

    sess = Session(model=model, setting=setting, lang=lang, trace_path=Path(trace))
    tui.history(str(Path(trace).parent / ".history"))
    header()
    figures: list[str] = []
    while True:
        try:
            typer.echo()
            q = tui.read_question(tui.prompt_text("❯ ", tui.ACCENT + tui.BOLD))
        except (EOFError, KeyboardInterrupt):
            break
        if not q:
            if tty:
                continue  # an empty line on a terminal is nothing; Ctrl-D or /quit leaves
            break
        if q.startswith("/"):
            cmd = q.split()[0].lower()
            if cmd in ("/quit", "/exit", "/q"):
                break
            if cmd in ("/model", "/mode", "/lang"):
                if cmd == "/model":
                    model = tui.select("Model", models, model)
                elif cmd == "/mode":
                    setting = tui.select("Mode", modes, setting)
                else:
                    lang = tui.select("Language", langs, lang)
                old = sess  # same conversation, new settings
                sess = Session(model=model, setting=setting, lang=lang, trace_path=Path(trace))
                sess.history, sess.ctx = old.history, old.ctx
            elif cmd == "/new":
                sess = Session(model=model, setting=setting, lang=lang, trace_path=Path(trace))
                figures.clear()
                header()
            elif cmd == "/theme":
                theme = "light" if theme == "dark" else "dark"
                tui.set_theme(theme)
                header()
            elif cmd == "/open" and figures:
                subprocess.Popen(
                    ["xdg-open", figures[-1]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                )
            elif cmd == "/open":
                typer.echo(tui.color("  no figure yet", tui.DIM))
            else:
                typer.echo(CHAT_HELP)
            continue
        if tty:
            typer.echo()
            live = tui.LiveAnswer()
            try:
                rec = sess.ask(q, on_event=live.event)
            except KeyboardInterrupt:
                live.live.stop()
                typer.echo(tui.color("  interrupted", tui.DIM))
                continue
            live.close(_chat_body(rec, visible_text))
        else:
            rec = sess.ask(q)
            typer.echo(_chat_body(rec, visible_text))
        for f in rec.get("figures", []):
            figures.append(str(Path(f["png"]).resolve()))
            link = f"\033]8;;file://{figures[-1]}\033\\{f['caption'] or 'figure'}\033]8;;\033\\"
            typer.echo(
                f"  {tui.color('▣', tui.ACCENT)} {link if tty else figures[-1]}  "
                + tui.color("/open to view", tui.DIM)
            )
        via = getattr(sess.adapter, "last_used", None) or model
        n = len(rec["tool_calls"])
        meta = f"{rec['seconds']:.0f} s · {via}" + (f" · {n} tool" + "s" * (n != 1) if n else "")
        typer.echo(
            tui.color(f"\n  {meta}" + (f" · {rec['error']}" if rec["error"] else ""), tui.DIM)
        )


if __name__ == "__main__":
    app()
