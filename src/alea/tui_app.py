"""Full-screen terminal chat (Textual): `alea chat` on a terminal. `alea chat --plain` is line mode.

Same engine as the web page and line mode (ui.Session); answers stream in as Markdown with math
converted to Unicode. Dark theme orange, light theme blue on light grey.
"""

from __future__ import annotations

import subprocess
import time
from pathlib import Path

from rich.text import Text
from textual import on, work
from textual.app import App, ComposeResult, SystemCommand
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.content import Content
from textual.theme import Theme
from textual.widgets import Button, Footer, Markdown, Select, Static, TextArea

from alea import tui
from alea.ui import CHOICES, SETTINGS, Session, available, streaming_text, visible_text

THEMES = {
    "dark": Theme(
        name="alea-dark",
        primary="#ff8a1f",
        accent="#ffc04d",
        success="#5cc595",
        error="#ff7b72",
        foreground="#ececef",
        background="#141416",
        surface="#1c1d21",
        panel="#26282d",
        dark=True,
    ),
    "light": Theme(
        name="alea-light",
        primary="#2c64c9",
        accent="#14243a",
        success="#1f7a55",
        error="#b3261e",
        foreground="#14243a",
        background="#eef0f3",
        surface="#f7f8fa",
        panel="#e2e6ec",
        dark=False,
    ),
}
EXAMPLES = {
    "fr": [
        "Combien d'anagrammes du mot MAMMOUTH ?",
        "On lance 3 pièces équilibrées : probabilité d'obtenir exactement 2 faces ?",
        "X suit une loi binomiale B(10, 1/4) : calcule P(X = 3).",
    ],
    "en": [
        "How many anagrams of the word MAMMOTH?",
        "Three fair coins are tossed: probability of exactly 2 heads?",
        "X follows a binomial B(10, 1/4): compute P(X = 3).",
    ],
}
PLACEHOLDER = {"fr": "Pose une question de probabilités…", "en": "Ask a probability question…"}
HINT = {
    "fr": "↵ envoyer · Ctrl+J à la ligne · /help",
    "en": "↵ send · Ctrl+J new line · /help",
}
HELP = """**Commandes / commands**

| | |
|---|---|
| `/model` `/mode` `/lang` | change the model, mode or language (or use the pickers below) |
| `/new` · Ctrl+N | new conversation |
| `/theme` · Ctrl+T | dark ↔ light |
| `/open` · Ctrl+O | open the last figure |
| `/quit` · Ctrl+Q | leave |
| Ctrl+P | all commands |

Paste several lines at once, or press **Ctrl+J** for a new line."""


def _md(text: str) -> str:
    """Model markdown with math as Unicode; display formulas become quotes (an accent bar)."""
    return tui.latex_text(text, display=lambda m: f"\n\n> {m}\n\n")


class Prompt(TextArea):
    """Enter sends, Ctrl+J adds a line, ↑/↓ on the first/last line walk the question history."""

    BINDINGS = [Binding("ctrl+j", "newline", "new line", show=False)]

    def __init__(self, **kw) -> None:
        super().__init__(soft_wrap=True, compact=True, **kw)
        self.past: list[str] = []
        self.pos = 0

    def action_newline(self) -> None:
        self.insert("\n")

    async def _on_key(self, event) -> None:
        if event.key == "enter":
            event.prevent_default()
            event.stop()
            text = self.text.strip()
            if text:
                self.past.append(text)
                self.pos = len(self.past)
                self.text = ""
                self.app.submit(text)
            return
        if event.key == "up" and self.cursor_location[0] == 0 and self.past:
            event.prevent_default()
            self.pos = max(self.pos - 1, 0)
            self.text = self.past[self.pos]
            self.move_cursor(self.document.end)
            return
        if event.key == "down" and self.cursor_location[0] == self.document.line_count - 1:
            if self.pos < len(self.past):
                event.prevent_default()
                self.pos += 1
                self.text = self.past[self.pos] if self.pos < len(self.past) else ""
                self.move_cursor(self.document.end)
                return
        await super()._on_key(event)


SPIN = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"


class Answer(Vertical):
    """One assistant turn: tool chips, the streamed answer, then a footer line."""

    def compose(self) -> ComposeResult:
        yield Static("⬡ ALEA", classes="who")
        yield Vertical(classes="tools")
        yield Static(classes="wait")
        yield Markdown(classes="body")
        yield Static(classes="meta")

    def on_mount(self) -> None:
        self.t0, self.word = time.monotonic(), {"fr": "réflexion", "en": "thinking"}[self.app.lang]
        self.timer = self.set_interval(0.1, self._tick)
        self._tick()

    def _tick(self) -> None:
        wait = self.query_one(".wait", Static)
        if not wait.display:
            self.timer.stop()
            return
        n = time.monotonic() - self.t0
        wait.update(
            Content.from_markup(
                f"[$primary]{SPIN[int(n * 10) % 10]}[/] [dim]$w · {n:.0f} s[/]", w=self.word
            )
        )


class AleaApp(App):
    CSS = """
    Screen { background: $background; }
    #top { dock: top; height: 1; padding: 0 2; color: $text-muted; background: $background; }
    #chat { height: 1fr; padding: 0 3; scrollbar-size-vertical: 1; }
    #logo { width: 100%; content-align: center top; padding: 1 0 0 0; }
    #welcome { height: auto; align-horizontal: center; padding: 0 0 1 0; }
    #welcome .sub { width: auto; color: $text-muted; margin: 1 0 2 0; }
    #welcome Button { width: auto; min-width: 0; height: 1; margin: 0 0 1 0; padding: 0 2;
                      border: none; background: $surface; color: $text-muted; text-style: none; }
    #welcome Button:hover, #welcome Button:focus { background: $primary 20%; color: $foreground; }
    .user-row { height: auto; align-horizontal: right; margin: 2 0 0 0; }
    .user { width: auto; max-width: 75%; padding: 1 2; background: $primary 12%;
            border-right: outer $primary; }
    Answer { height: auto; margin: 1 0 0 0; padding: 0 0 0 2; border-left: outer $primary 35%; }
    Answer .who { color: $primary; text-style: bold; margin: 0 0 1 0; }
    Answer .tools { height: auto; }
    Answer .tool { color: $text-muted; }
    Answer .tools.used { margin: 0 0 1 0; }
    Answer .body { margin: 0; padding: 0; background: transparent; }
    Answer .meta { color: $text-muted; }
    MarkdownBlockQuote { border-left: outer $primary; background: $surface; color: $foreground; }
    #composer { height: auto; padding: 0 2 0 2; }
    Prompt { height: auto; max-height: 8; min-height: 3; padding: 0 1;
             border: round $primary 40%; background: $surface; }
    Prompt:focus { border: round $primary; }
    #bar { height: 1; margin: 0 1; }
    #bar Select { margin: 0 2 0 0; }
    #bar #model { width: 40; }
    #bar #mode { width: 34; }
    #bar #lang { width: 8; }
    #bar .hint { width: 1fr; content-align: right middle; color: $text-muted; }
    """
    BINDINGS = [
        Binding("ctrl+n", "new_chat", "New chat"),
        Binding("ctrl+t", "toggle_theme", "Theme"),
        Binding("ctrl+o", "open_figure", "Figure"),
        Binding("ctrl+q", "quit", "Quit"),
    ]

    def __init__(self, model: str | None, setting: str | None, lang: str | None, theme: str,
                 trace: str) -> None:  # fmt: skip
        super().__init__()
        self.models = [m for m in CHOICES if available(m)]
        self.model = model or self.models[0]
        self.setting, self.lang, self.mode = setting or "s4", lang or "fr", theme
        self.trace = Path(trace)
        self.sess = self._session()
        self.figures: list[str] = []
        self.busy = False
        for t in THEMES.values():
            self.register_theme(t)
        self.theme = THEMES[theme].name

    def _session(self, keep: Session | None = None) -> Session:
        s = Session(self.model, self.setting, self.lang, self.trace)
        if keep:  # same conversation, new settings
            s.history, s.ctx = keep.history, keep.ctx
        return s

    # ---------- layout
    def compose(self) -> ComposeResult:
        yield Static(id="top")
        with VerticalScroll(id="chat"):
            yield Static(self._logo(), id="logo")
            yield self._welcome()
        with Vertical(id="composer"):
            yield Prompt(id="prompt", placeholder=PLACEHOLDER[self.lang])
            with Horizontal(id="bar"):
                yield Select(self._model_opts(), value=self.model, allow_blank=False,
                             compact=True, id="model")  # fmt: skip
                yield Select(self._mode_opts(), value=self.setting, allow_blank=False,
                             compact=True, id="mode")  # fmt: skip
                yield Select([("FR", "fr"), ("EN", "en")], value=self.lang, allow_blank=False,
                             compact=True, id="lang")  # fmt: skip
                yield Static(HINT[self.lang], classes="hint")
        yield Footer()

    def _logo(self) -> Text:
        tui.set_theme(self.mode)  # the logo's gradient follows the theme
        return Text.from_ansi(tui.logo(force=True).strip("\n"))

    def _welcome(self) -> Vertical:
        sub = {
            "fr": "Chaque nombre de la réponse vient d'un calcul exact vérifié.",
            "en": "Every number in the answer comes from a verified exact calculation.",
        }[self.lang]
        return Vertical(
            Static(sub, classes="sub"),
            *(
                Button(Content.from_markup("[$primary]›[/]  $q", q=ex), name=ex, compact=True)
                for ex in EXAMPLES[self.lang]
            ),
            id="welcome",
        )

    def _model_opts(self) -> list[tuple[str, str]]:
        opts = [(CHOICES[m][self.lang == "en"], m) for m in self.models]
        if self.model not in self.models:  # a config asked for by name (--model)
            opts.append((self.model, self.model))
        return opts

    def _mode_opts(self) -> list[tuple[str, str]]:
        return [(v[self.lang == "en"], k) for k, v in SETTINGS.items()]

    def on_mount(self) -> None:
        self._status()
        self.query_one(Prompt).focus()

    def _status(self, extra: str = "") -> None:
        name = CHOICES.get(self.model, (self.model, self.model))[self.lang == "en"]
        rest = f"  ·  {name}" + (f"  ·  {extra}" if extra else "")
        top = Content.from_markup("[bold $primary]⬡ ALEA[/][dim]$rest[/]", rest=rest)
        self.query_one("#top", Static).update(top)

    # ---------- settings
    @on(Select.Changed)
    def _changed(self, event: Select.Changed) -> None:
        if event.value is Select.BLANK:
            return
        key = event.select.id
        if key == "model" and event.value != self.model:
            self.model = str(event.value)
        elif key == "mode" and event.value != self.setting:
            self.setting = str(event.value)
        elif key == "lang" and event.value != self.lang:
            self.lang = str(event.value)
            self.query_one("#model", Select).set_options(self._model_opts())
            self.query_one("#model", Select).value = self.model
            self.query_one("#mode", Select).set_options(self._mode_opts())
            self.query_one("#mode", Select).value = self.setting
            self.query_one("#bar .hint", Static).update(HINT[self.lang])
            self.query_one(Prompt).placeholder = PLACEHOLDER[self.lang]
        else:
            return
        self.sess = self._session(keep=self.sess)
        self._status()

    def get_system_commands(self, screen):
        yield from super().get_system_commands(screen)
        yield SystemCommand("New chat", "Start a new conversation", self.action_new_chat)
        yield SystemCommand(
            "Toggle theme", "Dark (orange) ↔ light (blue)", self.action_toggle_theme
        )
        yield SystemCommand("Open figure", "Open the last figure", self.action_open_figure)
        for m in self.models:
            yield SystemCommand(
                f"Model: {CHOICES[m][1]}", "Switch model", lambda m=m: self._pick("model", m)
            )
        for k, v in SETTINGS.items():
            yield SystemCommand(f"Mode: {v[1]}", "Switch mode", lambda k=k: self._pick("mode", k))

    def _pick(self, which: str, value: str) -> None:
        self.query_one(f"#{which}", Select).value = value

    # ---------- actions
    def action_new_chat(self) -> None:
        if self.busy:
            return
        self.sess = self._session()
        self.figures.clear()
        chat = self.query_one("#chat", VerticalScroll)
        chat.remove_children(chat.children[1:])  # keep the logo
        chat.mount(self._welcome())
        self._status()

    def action_toggle_theme(self) -> None:
        self.mode = "light" if self.mode == "dark" else "dark"
        self.theme = THEMES[self.mode].name
        self.query_one("#logo", Static).update(self._logo())
        self._status()

    def action_open_figure(self) -> None:
        if self.figures:
            subprocess.Popen(["xdg-open", self.figures[-1]], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)  # fmt: skip
        else:
            self.notify("no figure yet", timeout=2)

    def action_open_path(self, path: str) -> None:
        subprocess.Popen(["xdg-open", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    @on(Button.Pressed, "#welcome Button")
    def _example(self, event: Button.Pressed) -> None:
        self.submit(event.button.name or "")

    # ---------- asking
    def submit(self, text: str) -> None:
        if text.startswith("/"):
            self._command(text.split()[0].lower())
            return
        if self.busy:
            self.notify("wait for the current answer", timeout=2)
            return
        chat = self.query_one("#chat", VerticalScroll)
        for w in chat.query("#welcome"):
            w.remove()
        row = Horizontal(classes="user-row")
        chat.mount(row)
        row.mount(Static(text, classes="user"))
        answer = Answer()
        chat.mount(answer)
        chat.scroll_end(animate=False)
        self.busy = True
        self._status("…")
        self._ask(text, answer)

    def _command(self, cmd: str) -> None:
        actions = {
            "/new": self.action_new_chat,
            "/theme": self.action_toggle_theme,
            "/open": self.action_open_figure,
            "/quit": self.exit,
            "/exit": self.exit,
            "/q": self.exit,
            "/model": lambda: self._open_select("model"),
            "/mode": lambda: self._open_select("mode"),
            "/lang": lambda: self._open_select("lang"),
        }
        if cmd in actions:
            actions[cmd]()
            return
        chat = self.query_one("#chat", VerticalScroll)
        chat.mount(Markdown(HELP, classes="help"))
        chat.scroll_end(animate=False)

    def _open_select(self, which: str) -> None:
        sel = self.query_one(f"#{which}", Select)
        sel.focus()
        sel.action_show_overlay()

    @work(thread=True, exclusive=True)
    def _ask(self, text: str, answer: Answer) -> None:
        raw = {"text": "", "t": 0.0}

        def event(kind: str, data) -> None:
            if kind == "turn":
                raw["text"] = ""
            elif kind == "text":
                raw["text"] += data
                if time.monotonic() - raw["t"] > 0.08:  # redraw at most ~12 times a second
                    raw["t"] = time.monotonic()
                    shown = streaming_text(raw["text"])
                    self.call_from_thread(self._show_text, answer, shown)
            elif kind == "tool":
                self.call_from_thread(self._show_tool, answer, data)

        try:
            rec = self.sess.ask(text, on_event=event)
        except Exception as e:  # keep the app alive: show the failure in the conversation
            self.call_from_thread(self._show_error, answer, f"{type(e).__name__}: {e}")
            return
        self.call_from_thread(self._done, answer, rec)

    def _show_text(self, answer: Answer, shown: str) -> None:
        if shown.strip():
            answer.query_one(".wait").display = False
            answer.query_one(".body", Markdown).update(_md(shown))
            self.query_one("#chat", VerticalScroll).scroll_end(animate=False)

    def _show_tool(self, answer: Answer, call: dict) -> None:
        res = call["result"]
        out = res.get("error") or res.get("exact") or res.get("caption", "")
        mark = "[$success]✓[/]" if not call["is_error"] else "[$error]✗[/]"
        line = Content.from_markup(
            f"{mark} [dim]$name[/]  [bold]$out[/]", name=call["name"], out=str(out)
        )
        tools = answer.query_one(".tools", Vertical)
        tools.add_class("used")
        tools.mount(Static(line, classes="tool"))

    def _show_error(self, answer: Answer, msg: str) -> None:
        answer.query_one(".wait").display = False
        answer.query_one(".meta", Static).update(Content.from_markup("[$error]$msg[/]", msg=msg))
        self.busy = False
        self._status()

    def _done(self, answer: Answer, rec: dict) -> None:
        from alea.cli import _chat_body

        answer.query_one(".wait").display = False
        answer.query_one(".body", Markdown).update(_md(_chat_body(rec, visible_text)))
        tools = answer.query_one(".tools", Vertical)
        for f in rec.get("figures", []):
            path = str(Path(f["png"]).resolve())
            self.figures.append(path)
            link = f"[@click=app.open_path('{path}')]▣ {f['caption'] or 'figure'}[/]  [dim]click or Ctrl+O[/]"
            tools.mount(Static(link, classes="tool"))
        via = getattr(self.sess.adapter, "last_used", None) or self.model
        n = len(rec["tool_calls"])
        meta = f"{rec['seconds']:.0f} s · {via}" + (f" · {n} tool" + "s" * (n != 1) if n else "")
        if rec["error"]:
            meta += f" · {rec['error']}"
        answer.query_one(".meta", Static).update(Text(meta, style="dim"))
        self.query_one("#chat", VerticalScroll).scroll_end(animate=False)
        self.busy = False
        self._status()


def run(model: str | None, setting: str | None, lang: str | None, theme: str, trace: str) -> None:
    AleaApp(model, setting, lang, theme, trace).run()
