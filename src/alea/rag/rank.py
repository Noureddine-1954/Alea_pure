"""Rankers: standard BM25, and balanced BM25 (>= 2 definition/law chunks with matching tools in the top 5)."""

from __future__ import annotations

from collections import Counter

from alea.rag.chunk import Chunk
from alea.rag.index import Index

LAW_KINDS = {"definition", "table", "property", "theorem"}


def standard(index: Index, query: str, k: int = 5) -> list[Chunk]:
    return [c for s, c in index.scores(query)[:k] if s > 0]


def balanced(index: Index, query: str, k: int = 5, pool: int = 30, need: int = 2) -> list[Chunk]:
    ranked = [c for s, c in index.scores(query)[:pool] if s > 0]
    top = ranked[:k]
    # tools the query is about: votes from the 5 best chunks, weighted by rank
    votes: Counter[str] = Counter()
    for i, c in enumerate(top):
        for t in c.related_tools:
            votes[t] += k - i
    if not votes:
        return top
    wanted = {t for t, _ in votes.most_common(2)}

    def good(c: Chunk) -> bool:
        return c.kind in LAW_KINDS and bool(wanted & set(c.related_tools))

    have = sum(good(c) for c in top)
    extra = [c for c in ranked[k:] if good(c)][: max(0, need - have)]
    if not extra:
        return top
    keep = [c for c in top if good(c)] + [c for c in top if not good(c)]
    keep = keep[: k - len(extra)]
    # restore original rank order for the result
    order = {c.id: i for i, c in enumerate(ranked)}
    return sorted(keep + extra, key=lambda c: order[c.id])


RANKERS = {"standard": standard, "balanced": balanced}
