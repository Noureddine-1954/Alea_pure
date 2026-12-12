"""Terminal niceties for `alea chat`: logo, dark/light accent, numbered menus, spinner, typewriter.

Everything degrades to plain text when stdout is not a TTY, so pipes, tests and
the grader see the exact bytes with no escape codes and no artificial delay.
"""

import itertools
import re
import sys
import threading
import time
from contextlib import contextmanager


def _rgb(h: str) -> tuple[int, int, int]:
    return int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)


def _fg(h: str) -> str:
    return "\033[38;2;{};{};{}m".format(*_rgb(h))


# dark terminals: orange; light terminals: blue. (accent, gradient start, gradient end)
THEMES = {
    "dark": ("#ff8a1f", "#ff5a1f", "#ffc04d"),
    "light": ("#2c64c9", "#14243a", "#2f80ed"),
}
THEME = "dark"  # the CLI is dark by default; set_theme("light") switches
ACCENT = _fg(THEMES[THEME][0])
GREEN = "\033[38;2;92;197;149m"
RED = "\033[38;2;255;123;114m"
DIM = "\033[38;5;245m"
BOLD = "\033[1m"
OFF = "\033[0m"
TAGLINE = "Agent Logique d'Évaluation de l'Aléatoire"
_LOGO = (
    " █████╗ ██╗     ███████╗ █████╗ ",
    "██╔══██╗██║     ██╔════╝██╔══██╗",
    "███████║██║     █████╗  ███████║",
    "██╔══██║██║     ██╔══╝  ██╔══██║",
    "██║  ██║███████╗███████╗██║  ██║",
    "╚═╝  ╚═╝╚══════╝╚══════╝╚═╝  ╚═╝",
)


# The concept-paper mark (hexagon + inner Y) in braille dots, rendered once from its SVG;
# the second block says which cells belong to the Y (i) and which to the hexagon (o).
_MARK = (
    "⠀⠀⠀⠀⣀⣶⣀⠀⠀⠀⠀",
    "⢀⣤⠴⠋⠁⣿⠈⠑⠦⣤⡀",
    "⠀⡏⠀⠀⢀⣿⠀⠀⠀⢹⠀",
    "⠀⡇⣠⠴⠚⠛⠓⠦⣀⣸⠀",
    "⠘⠛⠧⣄⡀⠀⢀⣠⠼⠛⠁",
    "⠀⠀⠀⠀⠙⠿⠉⠀⠀⠀⠀",
)
_MARK_LAYER = (
    "    oio    ",
    "oooooiooooo",
    " o  ii   o ",
    " oiiiiiiio ",
    "oiooo oooio",
    "    ooo    ",
)


def set_theme(name: str) -> None:
    global THEME, ACCENT
    THEME, ACCENT = name, _fg(THEMES[name][0])


def _tty() -> bool:
    return sys.stdout.isatty()


def color(s: str, c: str) -> str:
    return f"{c}{s}{OFF}" if _tty() else s


def logo(force: bool = False) -> str:
    """The mark (hexagon + Y) beside a big ALEA in a left-to-right gradient, shadows dimmed. One
    plain line off a TTY unless `force` (the full-screen app renders it itself)."""
    if not (_tty() or force):
        return f"ALEA · {TAGLINE}"
    start, end = _rgb(THEMES[THEME][1]), _rgb(THEMES[THEME][2])
    width = len(_LOGO[0]) - 1

    def mix(t: float) -> str:
        return "\033[38;2;{};{};{}m".format(
            *(round(a + (b - a) * t) for a, b in zip(start, end, strict=True))
        )

    hexagon, y = mix(0.15), mix(1.0)  # like the paper: dark outline, bright inner Y
    rows = []
    for mark, layer, line in zip(_MARK, _MARK_LAYER, _LOGO, strict=True):
        out = [(y if k == "i" else hexagon) + ch for ch, k in zip(mark, layer, strict=True)]
        out.append(OFF + "   ")
        for i, ch in enumerate(line):
            out.append(mix(i / width) + "█" if ch == "█" else f"{DIM}{ch}")
        rows.append("  " + "".join(out) + OFF)
    pad = " " * (len(_MARK[0]) + 3)
    return "\n" + "\n".join(rows) + f"\n  {pad}{DIM}{TAGLINE}{OFF}\n"


def _read_key() -> str:
    import termios
    import tty

    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        k = sys.stdin.read(1)
        if k == "\x1b":
            k += sys.stdin.read(2)
        return k
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def select(title: str, options: list[tuple[str, str, str]], default: str) -> str:
    """Arrow-key menu (↑/↓ or j/k, Enter; digits jump). options: (value, feature, detail).
    Collapses to one summary line once chosen. Numbered prompt when not on a terminal."""
    i = next((n for n, o in enumerate(options) if o[0] == default), 0)
    if not (_tty() and sys.stdin.isatty()):
        return _numbered(title, options, i)
    width = max(len(f) for _, f, _ in options)

    def draw(first: bool) -> None:
        if not first:
            sys.stdout.write(f"\033[{len(options) + 1}F")  # back to the title line
        sys.stdout.write(f"\033[2K  {BOLD}{title}{OFF}  {DIM}↑↓ enter{OFF}\n")
        for n, (_, feature, detail) in enumerate(options):
            if n == i:
                row = f"  {ACCENT}❯ {BOLD}{feature.ljust(width)}{OFF}  {ACCENT}{detail}{OFF}"
            else:
                row = f"    {feature.ljust(width)}  {DIM}{detail}{OFF}"
            sys.stdout.write("\033[2K" + row + "\n")
        sys.stdout.flush()

    sys.stdout.write("\033[?25l")  # hide the cursor while choosing
    try:
        draw(True)
        while True:
            k = _read_key()
            if k in ("\x1b[A", "k"):
                i = (i - 1) % len(options)
            elif k in ("\x1b[B", "j"):
                i = (i + 1) % len(options)
            elif k.isdigit() and 1 <= int(k) <= len(options):
                i = int(k) - 1
            elif k in ("\r", "\n"):
                break
            elif k in ("\x03", "\x04", "q"):
                raise KeyboardInterrupt
            draw(False)
    finally:
        sys.stdout.write("\033[?25h")
    sys.stdout.write(f"\033[{len(options) + 1}F\033[J")  # collapse the menu
    value, feature, detail = options[i]
    print(f"  {GREEN}✔{OFF} {BOLD}{title}{OFF}  {feature}  {DIM}{detail}{OFF}")
    return value


def _numbered(title: str, options: list[tuple[str, str, str]], i: int) -> str:
    print(title)
    for n, (_, feature, detail) in enumerate(options, 1):
        print(f"  {n}) {feature}  {detail}".rstrip())
    while True:
        try:
            raw = input(f"  [{i + 1}] ").strip()
        except EOFError:
            raw = ""
        if not raw:
            return options[i][0]
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1][0]
        if any(raw == v for v, _, _ in options):
            return raw
        print(f"  type 1-{len(options)}")


@contextmanager
def spinner(label: str):
    """Animate `label` with elapsed seconds while the block runs; no-op off a TTY."""
    if not _tty():
        yield
        return
    stop = threading.Event()
    t0 = time.monotonic()

    def spin():
        for f in itertools.cycle("⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"):
            if stop.is_set():
                break
            secs = int(time.monotonic() - t0)
            sys.stdout.write(f"\r  {ACCENT}{f}{OFF} {DIM}{label} · {secs}s{OFF}\033[K")
            sys.stdout.flush()
            time.sleep(0.08)

    t = threading.Thread(target=spin, daemon=True)
    t.start()
    try:
        yield
    finally:
        stop.set()
        t.join()
        sys.stdout.write("\r\033[K")  # erase the spinner line
        sys.stdout.flush()


_SYMBOLS = {
    "times": "×", "cdot": "·", "cdots": "⋯", "ldots": "…", "dots": "…", "leq": "≤", "le": "≤",
    "geq": "≥", "ge": "≥", "neq": "≠", "ne": "≠", "approx": "≈", "infty": "∞", "to": "→",
    "rightarrow": "→", "Rightarrow": "⇒", "iff": "⇔", "sim": "~", "in": "∈", "notin": "∉",
    "cap": "∩", "cup": "∪", "subset": "⊂", "sum": "Σ", "prod": "Π", "int": "∫", "pm": "±",
    "mid": "|", "emptyset": "∅", "varnothing": "∅", "forall": "∀", "exists": "∃",
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "Delta": "Δ", "epsilon": "ε",
    "varepsilon": "ε", "theta": "θ", "lambda": "λ", "mu": "μ", "pi": "π", "rho": "ρ",
    "sigma": "σ", "Sigma": "Σ", "phi": "φ", "varphi": "φ", "Phi": "Φ", "omega": "ω",
    "Omega": "Ω", "chi": "χ", "tau": "τ", "%": "%", "_": "_", "&": "&",
}  # fmt: skip
_SUP = str.maketrans("0123456789+-=()nkixapjmt", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿᵏⁱˣᵃᵖʲᵐᵗ")
_SUB = str.maketrans("0123456789+-=()kinjxpmtaeo", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₖᵢₙⱼₓₚₘₜₐₑₒ")
_SETS = {"N": "ℕ", "Z": "ℤ", "Q": "ℚ", "R": "ℝ", "C": "ℂ"}


def _script(s: str, table: dict, mark: str) -> str:
    t = s.translate(table)
    if all(a != b for a, b in zip(s, t, strict=True)):  # every char has a Unicode super/subscript
        return t
    return f"{mark}({s})" if len(s) > 1 else mark + s


def _wrap(s: str) -> str:  # a/b needs parentheses around sums, not around 2 or n!
    s, top = s.strip(), s.strip()
    while (u := re.sub(r"\([^()]*\)", "", top)) != top:  # look only outside parentheses
        top = u
    return f"({s})" if re.search(r"[\s+\-]", top) else s


def latex_text(s: str, display=None, inline=None) -> str:
    """Math segments ($..$, $$..$$, \\(..\\), \\[..\\]) -> readable Unicode; prose is untouched.
    display/inline wrap the converted math (the web UI wraps it in HTML)."""
    display = display or (lambda m: "\n\n    " + m + "\n\n")
    inline = inline or (lambda m: m)
    s = re.sub(
        r"\s*(?:\$\$(.+?)\$\$|\\\[(.+?)\\\])\s*",
        lambda m: display(_math(m[1] or m[2]).strip()),
        s,
        flags=re.S,
    )
    s = re.sub(r"\$(.+?)\$|\\\((.+?)\\\)", lambda m: inline(_math(m[1] or m[2])), s, flags=re.S)
    return re.sub(r"\n{3,}", "\n\n", s).strip("\n")


def _math(s: str) -> str:
    s = s.replace("\\{", "\x00").replace("\\}", "\x01")  # set braces survive brace cleanup
    s = re.sub(r"\\(left|right|displaystyle|big|Big)\b\.?", "", s)
    s = re.sub(r"\\[,;:!]|\\q?quad\b", " ", s)
    s = re.sub(r"\\mathbb\{(\w)\}", lambda m: _SETS.get(m[1], m[1]), s)
    while True:  # innermost groups first, so nested \frac{\lambda^k}{k!} works
        t = re.sub(
            r"\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}", lambda m: f"{_wrap(m[1])}/{_wrap(m[2])}", s
        )
        t = re.sub(r"\\binom\{([^{}]*)\}\{([^{}]*)\}", r"C(\1, \2)", t)
        t = re.sub(r"\\sqrt\{([^{}]*)\}", lambda m: "√" + _wrap(m[1]), t)
        t = re.sub(r"\\(?:overline|bar)\{([^{}]*)\}", lambda m: m[1] + "\u0305", t)
        t = re.sub(
            r"\\(?:text|mathrm|mathbf|mathcal|mathit|operatorname|textbf)\{([^{}]*)\}", r"\1", t
        )
        t = re.sub(r"\\([A-Za-z]+|[%_&])", lambda m: _SYMBOLS.get(m[1], m[0]), t)
        t = re.sub(r"\^\{([^{}]*)\}|\^([^\s(])", lambda m: _script(m[1] or m[2], _SUP, "^"), t)
        t = re.sub(
            r"_\{([^{}]*)\}|(?<=[A-Za-zΣ)])_([A-Za-z0-9])",
            lambda m: _script(m[1] or m[2], _SUB, "_"),
            t,
        )
        t = re.sub(r"\{([^{}]*)\}", r"\1", t) if t == s else t  # leftover grouping braces
        if t == s:  # done: drop unknown commands' backslash, restore set braces
            s = re.sub(r"\\([A-Za-z]+)", r"\1", s)
            return s.replace("\x00", "{").replace("\x01", "}")
        s = t


def _console(width: int | None = None):
    import shutil

    from rich.console import Console
    from rich.theme import Theme

    accent = THEMES[THEME][0]
    styles = {
        "markdown.h1": f"bold {accent}",
        "markdown.h2": f"bold {accent}",
        "markdown.h3": "bold",
        "markdown.h4": "bold",
        "markdown.strong": "bold",
        "markdown.item.bullet": accent,
        "markdown.item.number": accent,
        "markdown.code": accent,
        "markdown.block_quote": accent,  # display formulas: an accent bar, see _md
    }
    width = width or min(shutil.get_terminal_size().columns, 92)
    return Console(width=width, theme=Theme(styles), highlight=False)


def _md(text: str):
    """Markdown with math as Unicode (display formulas as a quote: an accent bar), indented."""
    from rich.markdown import Markdown
    from rich.padding import Padding

    md = latex_text(text, display=lambda m: f"\n\n> {m}\n\n")
    return Padding(Markdown(md, hyperlinks=False), (0, 2))


def render_md(text: str) -> str:
    """Markdown (math as Unicode) -> ANSI via rich, indented, at most 92 columns. Plain off a TTY."""
    if not _tty():
        return text
    console = _console()
    with console.capture() as cap:
        console.print(_md(text))
    # rich pads every line to the full width: drop that padding
    return re.sub(r"(?:[ \t]|\x1b\[[0-9;]*m)+$", OFF, cap.get().rstrip(), flags=re.M)


class LiveAnswer:
    """Streams one answer in the terminal: finished paragraphs are printed for good, only the
    paragraph being written stays live (so long answers never overflow the live region).
    Feed it solve()'s on_event; call close(final_text) at the end."""

    def __init__(self, label: str = "thinking"):
        from rich.live import Live

        self.console = _console()
        self.label, self.t0 = label, time.monotonic()
        self.text, self.done = "", 0  # current turn's raw text; chars of it already printed
        self.last = None  # kind of the last printed piece, for spacing
        self.live = Live(self, console=self.console, refresh_per_second=10, transient=True)
        self.live.start()

    def __rich__(self):
        from rich.text import Text

        from alea.ui import streaming_text

        pending = streaming_text(self.text)[self.done :].strip()
        if pending:
            return _md(pending)
        f = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"[int((time.monotonic() - self.t0) * 12) % 10]
        secs = int(time.monotonic() - self.t0)
        accent = THEMES[THEME][0]
        return Text.assemble(("  " + f + " ", accent), (f"{self.label} · {secs}s", "grey58"))

    def event(self, kind: str, data) -> None:
        if kind == "turn":  # a new model call: its text starts fresh
            self._flush(final=True)
            self.text, self.done = "", 0
        elif kind == "text":
            self.text += data
            self._flush()
        elif kind == "tool":
            self._flush(final=True)
            res = data["result"]
            out = res.get("error") or res.get("exact") or res.get("caption", "")
            ok = not data["is_error"]
            mark = f"[{'#5cc595' if ok else '#ff7b72'}]{'✓' if ok else '✗'}[/]"
            self._print(f"  {mark} [grey58]{data['name']} →[/] {out}", gap=False)

    def _print(self, renderable, gap: bool) -> None:
        """One blank line between pieces (none between consecutive tool chips), whatever
        margins rich adds around paragraphs and lists."""
        from rich.text import Text

        scratch = _console(self.console.width)  # not the live console: its refreshes would leak in
        scratch.force_terminal, scratch._color_system = True, self.console._color_system
        with scratch.capture() as cap:
            scratch.print(renderable)
        if self.last is not None and (gap or self.last == "text"):
            self.console.print()
        blank = r"(?:[ \t]|\x1b\[[0-9;]*m)*"
        body = re.sub(rf"^(?:{blank}\n)+|(?:\n{blank})+$", "", cap.get().rstrip("\n"))
        self.console.print(Text.from_ansi(body))
        self.last = "text" if gap else "tool"

    def _flush(self, final: bool = False) -> None:
        """Print the finished paragraphs (all of the shown text when final) above the live area."""
        from alea.ui import streaming_text

        shown = streaming_text(self.text)
        end = len(shown) if final else shown.rfind("\n\n")
        if final or end > self.done:
            block = shown[self.done : end].strip()
            if block and (final or shown[:end].count("```") % 2 == 0):  # not inside a fence
                self._print(_md(block), gap=True)
                self.done = end

    def close(self, body: str) -> None:
        """Flush the rest; if the last turn streamed no visible text, print `body` instead."""
        from alea.ui import streaming_text

        if not streaming_text(self.text).strip():
            self.text, self.done = body, 0
        self._flush(final=True)
        self.live.stop()


def read_question(prompt: str) -> str:
    """input() that keeps a pasted multi-line block together (and lines ending in a backslash)."""
    import select

    lines = [input(prompt)]
    while True:
        if lines[-1].endswith("\\"):
            lines[-1] = lines[-1][:-1]
            lines.append(input("  "))
        elif sys.stdin.isatty() and select.select([sys.stdin], [], [], 0.05)[0]:
            lines.append(input())  # the rest of a paste arrives at once
        else:
            return "\n".join(lines).strip()


def history(path: str) -> None:
    """↑/↓ recall and line editing for input(), saved to `path` between sessions."""
    try:
        import atexit
        import readline
    except ImportError:  # no readline on this platform: plain input still works
        return
    try:
        readline.read_history_file(path)
    except OSError:
        pass
    readline.set_history_length(500)
    atexit.register(readline.write_history_file, path)


def prompt_text(s: str, c: str) -> str:
    """Colored prompt for input(): escapes wrapped so readline measures the line correctly."""
    return f"\001{c}\002{s}\001{OFF}\002" if _tty() else s


def typewriter(text: str, cps: float = 180.0) -> None:
    """Reveal `text` progressively on a TTY, instantly otherwise. Output == text + newline."""
    if not _tty() or not text:
        sys.stdout.write(text + "\n")
        return
    delay = 1.0 / cps
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch == "\033":  # emit a whole escape sequence at once, never pause inside it
            j = i + 1
            while j < n and text[j] not in "mK":
                j += 1
            sys.stdout.write(text[i : j + 1])
            sys.stdout.flush()
            i = j + 1
            continue
        sys.stdout.write(ch)
        sys.stdout.flush()
        if ch != " ":  # don't pause on spaces: words land as units
            time.sleep(delay)
        i += 1
    sys.stdout.write("\n")
