"""Merge shard files of a run; reject shards from a different model file or commit."""

from __future__ import annotations

import json
from pathlib import Path

from alea.eval.runner import RUNS


class MergeError(ValueError):
    pass


def merge(run_id: str, allow_dirty: bool = False) -> Path:
    root = RUNS / run_id
    out = root / "merged.jsonl"
    rows, seen = [], set()
    shas, commits = set(), set()
    for f in sorted(root.glob("*/*/shard-*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            key = (r["model"], r["setting"], r["problem_id"])
            if key in seen:
                continue
            seen.add(key)
            shas.add((r["model"], r.get("model_sha256")))
            commits.add(
                r.get("commit", "unknown").removesuffix("-dirty")
                if allow_dirty
                else r.get("commit")
            )
            rows.append(r)
    per_model: dict[str, set] = {}
    for m, s in shas:
        per_model.setdefault(m, set()).add(s)
    bad = {m: s for m, s in per_model.items() if len(s) > 1}
    if bad:
        raise MergeError(f"shards use different model files: {bad}")
    if len(commits) > 1:
        raise MergeError(f"shards come from different commits: {sorted(commits)}")
    out.write_text(
        "".join(json.dumps(r, ensure_ascii=False, default=str) + "\n" for r in rows),
        encoding="utf-8",
    )
    return out
