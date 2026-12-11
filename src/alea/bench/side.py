"""Side sets (dev only): clarification, out of scope, explanation, figures, chat.

Answered items give `key: {family, params}`; the answer is filled from alea.bench.keys, never by hand.
"""

from __future__ import annotations

from typing import Any

import yaml

from alea.bench.keys import KEYS, load_all
from alea.bench.split import BENCH

SIDE = BENCH / "dev" / "side"
SETS = ("clarification", "out_of_scope", "explanation", "figures", "chat")


def _fill(rec: dict[str, Any]) -> dict[str, Any]:
    k = rec.pop("key", None)
    if k:
        load_all()
        value = KEYS[k["family"]][0](k["params"])
        rec["answer"] = {
            "type": "distribution"
            if isinstance(value, dict)
            else rec.pop("answer_type", "rational"),
            "value": value,
        }
        rec["params"] = k["params"]
        rec["key_family"] = k["family"]
    rec.setdefault("answer", None)
    rec.setdefault("tolerance", "exact")
    rec.setdefault("source", "authored")
    return rec


def load_side(name: str | None = None) -> list[dict[str, Any]]:
    out = []
    for s in [name] if name else SETS:
        path = SIDE / f"{s}.yaml"
        if path.exists():
            for r in yaml.safe_load(path.read_text(encoding="utf-8")) or []:
                if s == "chat":
                    out.append(r)  # chat scripts have their own shape, checked by test_bench
                else:
                    out.append(_fill(r))
    return [r for r in out if "turns" not in r] if name is None else out
