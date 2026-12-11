"""Recall@k of concepts (and tools) for each ranker on labeled queries."""

from __future__ import annotations

from pathlib import Path

import yaml

from alea import ROOT
from alea.rag.index import Index, default_index
from alea.rag.rank import RANKERS

QUERIES = ROOT / "bench" / "v1" / "retrieval" / "queries.yaml"


def recall(
    index: Index | None = None, path: Path = QUERIES, k: int = 5
) -> dict[str, dict[str, float]]:
    index = index or default_index()
    qs = yaml.safe_load(path.read_text(encoding="utf-8"))
    out = {}
    for name, rank in RANKERS.items():
        hit_c = hit_t = n_t = 0
        for item in qs:
            got = rank(index, item["q"], k)
            concepts = {x for c in got for x in c.concepts}
            hit_c += set(item["concepts"]) <= concepts
            if "tools" in item:
                n_t += 1
                hit_t += bool(set(item["tools"]) & {t for c in got for t in c.related_tools})
        out[name] = {"concepts": hit_c / len(qs)} | ({"tools": hit_t / n_t} if n_t else {})
    return out
