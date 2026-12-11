"""Course-adapted problems: statements and params from bench/v1/sources/, answers from alea.bench.keys."""

from __future__ import annotations

import yaml

from alea.bench.families import load
from alea.bench.keys import KEYS
from alea.bench.split import BENCH

COURSE = BENCH / "sources" / "course_adapted.yaml"


def course_adapted() -> list[dict]:
    fams = load()
    out = []
    for i, e in enumerate(yaml.safe_load(COURSE.read_text(encoding="utf-8")), 1):
        f, params = fams[e["family"]], e["params"]
        val = KEYS[f.id][0](params)
        out.append(
            {
                "id": f"{f.id}-c{i:03d}",
                "family": f.id,
                "chapter": f.chapter,
                "lang": "fr",
                "statement": e["statement"],
                "expected_status": "answered",
                "answer": {
                    "type": "distribution" if isinstance(val, dict) else f.answer_type,
                    "value": val,
                },
                "tolerance": f.tolerance,
                "interpretation": {"model": f.model(params), "assumptions": list(f.assumptions)},
                "gold_chunks": e["gold"],
                "required_tools": list(f.tools),
                "difficulty": f.difficulty,
                "source": "course-adapted",
                "params": params,
            }
        )
    return out
