"""Alea chat, web: one hand-written page (index.html) and a small JSON API, standard library only.

Start with `make web`, open http://127.0.0.1:7860. Local only (binds 127.0.0.1).
"""

from __future__ import annotations

import html
import json
import re
import sys
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from markdown_it import MarkdownIt

from alea.tui import latex_text
from alea.ui import CHOICES, SETTINGS, Session, available, trace_markdown, visible_text

HERE = Path(__file__).parent
PORT = 7860
MD = MarkdownIt("commonmark", {"html": True, "breaks": True}).enable("table")
TRACE = Path("runs/chat/traces.jsonl")
FIGURES = TRACE.parent / "figures"  # where Session saves plots
SESSIONS: dict[str, dict] = {}  # browser session id -> {"session": Session, "recs": [...]}
LOCK = threading.Lock()


def render(text: str) -> str:
    """Model markdown + LaTeX -> HTML. Math becomes Unicode in .math spans (no JS, works offline)."""
    text = latex_text(
        text,
        display=lambda m: f'\n\n<div class="math">{html.escape(m)}</div>\n\n',
        inline=lambda m: f'<span class="math">{html.escape(m)}</span>',
    )
    return MD.render(text)


def _search(query: str, k: int) -> list[dict]:  # search_course tool, offered only in the UI
    from alea.rag.index import default_index
    from alea.rag.rank import balanced

    return [
        {"id": c.id, "title": c.title, "text": c.text[:600]}
        for c in balanced(default_index(), query, k)
    ]


def options() -> dict:
    models = [m for m in CHOICES if available(m)]  # never offer a model that is not set up
    return {
        "models": [{"id": m, "fr": CHOICES[m][0], "en": CHOICES[m][1]} for m in models],
        "settings": [{"id": k, "fr": v[0], "en": v[1]} for k, v in SETTINGS.items()],
    }


def ask(body: dict) -> dict:
    sid, msg = str(body["sid"]), str(body["message"]).strip()
    model, setting, lang = body["model"], body["setting"], body["lang"]
    if model not in CHOICES or setting not in SETTINGS or lang not in ("fr", "en") or not msg:
        raise ValueError("bad request")
    with LOCK:
        entry = SESSIONS.get(sid)
        s = entry and entry["session"]
        if s is None or (s.model, s.setting, s.lang) != (model, setting, lang):
            entry = SESSIONS[sid] = {"session": Session(model, setting, lang, TRACE), "recs": []}
    rec = entry["session"].ask(msg, search=_search)
    entry["recs"].append(rec)
    from alea.cli import _chat_body

    via = getattr(entry["session"].adapter, "last_used", None) or model
    return {
        "html": render(_chat_body(rec, visible_text)),
        "figures": [f"/figures/{Path(f['png']).name}" for f in rec.get("figures", [])],
        "tools": [
            {
                "name": c["name"],
                "ok": not c["is_error"],
                "out": str(c["result"].get("error") or c["result"].get("exact") or "")[:80],
            }
            for c in rec["tool_calls"]
        ],
        "details": MD.render(trace_markdown(rec, lang)),
        "meta": f"{rec['seconds']:.0f} s · {via}",
        "turn": len(entry["recs"]) - 1,
    }


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str, extra: dict | None = None) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, data: dict) -> None:
        self._send(code, json.dumps(data, ensure_ascii=False).encode(), "application/json")

    def do_GET(self) -> None:
        url = urlparse(self.path)
        if url.path == "/":
            self._send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif url.path in ("/logo.svg", "/mark.svg", "/favicon.ico"):
            name = "mark.svg" if url.path == "/favicon.ico" else url.path[1:]
            self._send(200, (HERE / "assets" / name).read_bytes(), "image/svg+xml")
        elif url.path == "/api/options":
            self._json(200, options())
        elif m := re.fullmatch(r"/figures/([\w.-]+\.png)", url.path):  # no path traversal
            f = FIGURES / m[1]
            if f.is_file():
                self._send(200, f.read_bytes(), "image/png")
            else:
                self._json(404, {"error": "not found"})
        elif url.path == "/api/pdf":
            q = parse_qs(url.query)
            entry = SESSIONS.get(q.get("sid", [""])[0])
            turn = int(q.get("turn", ["-1"])[0])
            if not entry or not -len(entry["recs"]) <= turn < len(entry["recs"]):
                self._json(404, {"error": "no answer to export"})
                return
            from alea.export import to_pdf

            s = entry["session"]
            path = to_pdf(entry["recs"][turn], s.trace_path.parent / "export" / "solution.pdf")
            self._send(
                200,
                Path(path).read_bytes(),
                "application/pdf",
                {"Content-Disposition": 'attachment; filename="alea-solution.pdf"'},
            )
        else:
            self._json(404, {"error": "not found"})

    def do_POST(self) -> None:
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            if self.path == "/api/ask":
                self._json(200, ask(body))
            elif self.path == "/api/new":
                SESSIONS.pop(str(body.get("sid")), None)
                self._json(200, {"ok": True})
            else:
                self._json(404, {"error": "not found"})
        except (ValueError, KeyError, TypeError) as e:
            self._json(HTTPStatus.BAD_REQUEST, {"error": str(e)})
        except Exception as e:  # model or server failure: show it in the page, keep serving
            self._json(500, {"error": f"{type(e).__name__}: {str(e)[:300]}"})

    def log_message(self, *args) -> None:  # quiet console
        pass


def main(port: int = PORT) -> None:
    from alea.agent.adapters.fallback import exit_cleanly_on_signals

    exit_cleanly_on_signals()
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"ALEA web: http://127.0.0.1:{port}  (Ctrl-C to stop)", file=sys.stderr)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
