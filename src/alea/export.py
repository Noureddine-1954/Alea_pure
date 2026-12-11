"""Export one solution (a trace record) as a PDF: statement, explanation, tool steps, figures, sources."""

from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Any

import pymupdf

CSS = "body {font-family: sans-serif; font-size: 10pt;} h1 {font-size: 15pt;} h2 {font-size: 12pt; margin-top: 10pt;} code {font-family: monospace;}"


def _md(text: str) -> str:
    """Tiny Markdown → HTML (paragraphs, **bold**, `code`, lists). LaTeX stays as source text."""
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.splitlines()
        esc = [html.escape(x) for x in lines]
        esc = [re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", x) for x in esc]
        esc = [re.sub(r"`(.+?)`", r"<code>\1</code>", x) for x in esc]
        if all(x.lstrip().startswith(("- ", "* ")) for x in lines):
            out.append("<ul>" + "".join(f"<li>{x.lstrip()[2:]}</li>" for x in esc) + "</ul>")
        else:
            out.append("<p>" + "<br/>".join(esc) + "</p>")
    return "\n".join(out)


def to_pdf(rec: dict[str, Any], path: str | Path) -> Path:
    from alea.ui import visible_text

    fr = rec.get("lang", "fr") == "fr"
    parts = [
        f"<h1>ALEA · {'Solution' if fr else 'Solution'}</h1>",
        f"<h2>{'Énoncé' if fr else 'Problem'}</h2>",
        _md(rec["problem"]),
        f"<h2>{'Réponse' if fr else 'Answer'}</h2>",
        _md(visible_text(rec.get("answer_text", ""))),
    ]
    calls = [c for c in rec.get("tool_calls", []) if not c["is_error"]]
    if calls:
        parts.append(f"<h2>{'Calculs (outils)' if fr else 'Computations (tools)'}</h2><ul>")
        for c in calls:
            parts.append(
                f"<li><code>{html.escape(c['name'])}</code> → <code>{html.escape(str(c['result'].get('exact', '')))}</code></li>"
            )
            parts += [
                f"<li style='margin-left:12pt'>{html.escape(s)}</li>"
                for s in c["result"].get("steps", [])[:6]
            ]
        parts.append("</ul>")
    figs = rec.get("figures", [])
    for f in figs:
        parts.append(
            f"<p><img src='{Path(f['png']).name}' width='420'/><br/><i>{html.escape(f['caption'])}</i></p>"
        )
    srcs = sorted(set((rec.get("final") or {}).get("sources", [])) | set(rec.get("retrieved", [])))
    if srcs:
        parts.append(f"<h2>Sources</h2><p>{', '.join(srcs)}</p>")
    archive = pymupdf.Archive()
    for f in figs:
        archive.add(Path(f["png"]).read_bytes(), Path(f["png"]).name)
    story = pymupdf.Story(html="\n".join(parts), user_css=CSS, archive=archive)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = pymupdf.DocumentWriter(str(path))
    rect, where = pymupdf.paper_rect("a4"), pymupdf.paper_rect("a4") + (40, 40, -40, -40)
    more = True
    while more:
        dev = writer.begin_page(rect)
        more, _ = story.place(where)
        story.draw(dev)
        writer.end_page()
    writer.close()
    return path
