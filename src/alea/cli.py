"""Command line: alea chat | solve | corpus | tools."""

import sys

import typer

app = typer.Typer(help="ALEA probability tutor.", no_args_is_help=True)
corpus_app = typer.Typer(help="Course corpus: index, search.", no_args_is_help=True)
tools_app = typer.Typer(help="Tool layer: list and call tools.", no_args_is_help=True)
app.add_typer(corpus_app, name="corpus")
app.add_typer(tools_app, name="tools")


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
    model: str = "online-local",
    setting: str = "s4",
    lang: str = "fr",
    verbose: bool = typer.Option(True, help="Print tool calls"),
):
    """Solve one problem and print the answer."""
    from alea.agent.loop import solve as run

    _show(run(problem, model, setting, lang), verbose)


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
):
    """Chat in the terminal: full-screen app on a terminal, line mode with --plain or in pipes."""
    import subprocess
    from pathlib import Path

    from alea import tui
    from alea.agent.adapters.fallback import exit_cleanly_on_signals
    from alea.ui import CHOICES, SETTINGS, Session, available, visible_text

    exit_cleanly_on_signals()
    tui.set_theme(theme)
    models = [(m, *CHOICES[m][1].rstrip(")").split(" (")) for m in CHOICES if available(m)]
    if not models and not model:
        raise typer.Exit("no model is set up: add GROQ_API_KEY to .env or run `make install`")
    if tui._tty() and sys.stdin.isatty() and not plain:
        from alea.tui_app import run as run_app

        run_app(model, setting, lang, theme)
        return
    typer.echo(tui.logo())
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

    sess = Session(model=model, setting=setting, lang=lang)
    tui.history("runs/.history")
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
                sess = Session(model=model, setting=setting, lang=lang)
                sess.history, sess.ctx = old.history, old.ctx
            elif cmd == "/new":
                sess = Session(model=model, setting=setting, lang=lang)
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
