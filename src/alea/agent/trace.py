"""Run metadata for traces: commit hash, model file SHA-256, config, seed."""

from __future__ import annotations

import hashlib
import json
import subprocess
from functools import cache
from pathlib import Path
from typing import Any

from alea import ROOT


@cache
def commit() -> str:
    try:
        sha = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
        dirty = subprocess.run(
            ["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True
        ).stdout.strip()
        return sha + ("-dirty" if dirty else "")
    except (OSError, subprocess.CalledProcessError):
        f = ROOT / "COMMIT"  # written by scripts/kaggle_bundle.sh
        return f.read_text().strip() if f.exists() else "unknown"


@cache
def model_sha256(gguf: str | None) -> str | None:
    if not gguf:
        return None
    p = Path(gguf)
    side = p.with_name(p.name + ".sha256")
    if side.exists():
        return side.read_text().strip()
    if not p.exists():
        return None
    h = hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda: f.read(1 << 22), b""):
            h.update(block)
    return h.hexdigest()


def write_jsonl(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
