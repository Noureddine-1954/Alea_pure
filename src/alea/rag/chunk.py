"""Chunk the clean course Markdown: one chunk per slide, continuation slides merged."""

from __future__ import annotations

import json
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

import yaml

from alea import ROOT

HEADING = re.compile(r"^## \[(ch(\d)-s(\d+))\] (.+)$", re.M)  # "## [ch2-s36] Formule de Bayes"
CLEAN = ROOT / "corpus" / "clean"
META = ROOT / "corpus" / "chunk_meta.yaml"
KIND_RULES = [  # first match on the slide's bold labels
    ("table", r"Tableau|^\| "),
    ("theorem", r"\*\*Théorème"),
    ("definition", r"\*\*Définition"),
    ("property", r"\*\*(Propriété|Proposition|Moments)"),
    ("exercise", r"Exercice"),
    ("example", r"\*\*Exemple|Correction|Solution"),
    ("remark", r"\*\*Remarque"),
]


@dataclass
class Chunk:
    id: str  # first slide id, e.g. ch5-s11
    chapter: int
    title: str
    kind: str
    text: str
    slides: list[str] = field(default_factory=list)
    concepts: list[str] = field(default_factory=list)
    related_tools: list[str] = field(default_factory=list)


def _slides(md: str):
    parts = HEADING.split(md)
    for i in range(1, len(parts), 5):
        yield (
            parts[i],
            int(parts[i + 1]),
            int(parts[i + 2]),
            parts[i + 3].strip(),
            parts[i + 4].strip(),
        )


def _kind(title: str, body: str) -> str:
    if (
        re.match(r"(Plan|Cours de Probabilités|Objectifs)", title)
        or body.startswith("(Rappel du plan")
        or body == "(Page de section.)"
    ):
        return "plan"
    for kind, pat in KIND_RULES:
        if re.search(pat, title + "\n" + body, re.M):
            return kind
    return "other"


def _is_continuation(prev_kind: str, prev_title: str, title: str, body: str) -> bool:
    """A slide that only continues the previous one: same title, previous was an example or
    exercise statement, and this slide starts with no new labelled block."""
    starts_new = re.match(r"\*\*(Définition|Théorème|Propriété|Proposition|Exemple|Remarque)", body)
    return prev_kind in ("example", "exercise") and title == prev_title and not starts_new


def _meta() -> list[tuple[int, int, int, list[str], list[str]]]:
    out = []
    for e in yaml.safe_load(META.read_text(encoding="utf-8")):
        m = re.fullmatch(r"ch(\d)-s(\d+)\.\.s(\d+)", e["ids"])
        out.append((int(m.group(1)), int(m.group(2)), int(m.group(3)), e["concepts"], e["tools"]))
    return out


def build_chunks(clean_dir: Path = CLEAN) -> list[Chunk]:
    meta = _meta()
    chunks: list[Chunk] = []
    for path in sorted(clean_dir.glob("ch*.md")):
        for sid, ch, k, title, body in _slides(path.read_text(encoding="utf-8")):
            kind = _kind(title, body)
            if kind == "plan":
                continue
            prev = chunks[-1] if chunks and chunks[-1].chapter == ch else None
            if prev and _is_continuation(prev.kind, prev.title, title, body):
                prev.text += "\n\n" + body
                prev.slides.append(sid)
                continue
            c = Chunk(sid, ch, title, kind, body, [sid])
            for mc, a, b, concepts, tools in meta:
                if mc == ch and a <= k <= b:
                    c.concepts += [x for x in concepts if x not in c.concepts]
                    c.related_tools += [x for x in tools if x not in c.related_tools]
            chunks.append(c)
    return chunks


def write_chunks(chunks: list[Chunk], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        "\n".join(json.dumps(asdict(c), ensure_ascii=False) for c in chunks) + "\n",
        encoding="utf-8",
    )
