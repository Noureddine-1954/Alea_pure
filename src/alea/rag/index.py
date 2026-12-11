"""BM25 index over course chunks: accent folding, lowercase, French stopwords, Snowball stemming."""

from __future__ import annotations

import csv
import re
import unicodedata
from functools import cache

import bm25s
import Stemmer

from alea import ROOT
from alea.rag.chunk import Chunk, build_chunks

GLOSSARY = ROOT / "corpus" / "glossary_fr_en.csv"
STOP = set(
    """a au aux avec ce ces dans de des du elle en et eux il ils je la le les leur lui ma mais me meme mes moi mon ne nos
    notre nous on ou par pas pour qu que qui sa se ses son sur ta te tes toi ton tu un une vos votre vous c d j l m n s t y
    est sont etre ete avoir a ont cette cet celui celle ceux si alors donc car ni comme plus tres tout tous toute toutes
    soit soient fait faire peut peuvent quel quelle quels quelles on lorsque quand ainsi aussi
    the of and to in is are be for on with an by as at or from that this it what which""".split()
)
_stem = Stemmer.Stemmer("french")
_LATEX = re.compile(r"\\([a-zA-Z]+)")


def fold(text: str) -> str:
    t = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def tokenize(text: str) -> list[str]:
    t = _LATEX.sub(r" \1 ", text)
    words = re.findall(r"[a-z0-9]+", fold(t))
    return _stem.stemWords([w for w in words if w not in STOP and (len(w) > 1 or w.isdigit())])


@cache
def glossary() -> list[tuple[str, str]]:
    with GLOSSARY.open(encoding="utf-8") as f:
        rows = [(fold(r["en"]).strip(), r["fr"].strip()) for r in csv.DictReader(f)]
    return sorted(rows, key=lambda r: -len(r[0]))  # longest phrase first


def expand(query: str) -> str:
    """Append French glossary terms for every English term found (corpus is French)."""
    q = " " + re.sub(r"[^a-z0-9]+", " ", fold(query)) + " "
    extra = []
    for en, fr in glossary():
        if f" {en} " in q:
            extra.append(fr)
            q = q.replace(f" {en} ", " ")
    return query + (" " + " ".join(extra) if extra else "")


class Index:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.bm25 = bm25s.BM25(k1=1.2, b=0.75)
        self.bm25.index(
            [tokenize(f"{c.title} {c.title} {c.text} {' '.join(c.concepts)}") for c in chunks],
            show_progress=False,
        )

    def scores(self, query: str) -> list[tuple[float, Chunk]]:
        toks = tokenize(expand(query))
        if not toks:
            return []
        s = self.bm25.get_scores(toks)
        return sorted(
            ((float(v), c) for v, c in zip(s, self.chunks, strict=True)), key=lambda t: -t[0]
        )


@cache
def default_index() -> Index:
    return Index(build_chunks())
