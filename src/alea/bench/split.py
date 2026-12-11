"""Family-level dev/test split. Test files go ONLY to $ALEA_TEST_DIR; the repo keeps their hashes."""

from __future__ import annotations

import hashlib
import os
import random
from collections import defaultdict
from pathlib import Path

import yaml

from alea import ROOT
from alea.bench.families import Family, generate, load

BENCH = ROOT / "bench" / "v1"
HASHES = ROOT / "bench" / "test_hashes.txt"
SPLIT = BENCH / "split.yaml"


def assign(
    families: dict[str, Family], dev_share: float = 0.6, seed: int = 2026
) -> dict[str, list[str]]:
    """~60% of families per chapter to dev, the rest to test (deterministic)."""
    by_ch: dict[int, list[str]] = defaultdict(list)
    for f in families.values():
        by_ch[f.chapter].append(f.id)
    out = {"dev": [], "test": []}
    rng = random.Random(seed)
    for ch in sorted(by_ch):
        ids = sorted(by_ch[ch])
        rng.shuffle(ids)
        k = round(len(ids) * dev_share)
        out["dev"] += sorted(ids[:k])
        out["test"] += sorted(ids[k:])
    return out


def dump(rec: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(rec, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8"
    )


def write_split(per_family: int = 5, seed: int = 0, test_dir: str | None = None) -> dict[str, int]:
    fams = load()
    parts = assign(fams)
    SPLIT.write_text(
        yaml.safe_dump({"seed": 2026, "dev_share": 0.6, **parts}, sort_keys=False), encoding="utf-8"
    )
    counts = {"dev": 0, "test": 0}
    for fid in parts["dev"]:
        for rec in generate(fams[fid], per_family, seed):
            dump(rec, BENCH / "dev" / fid / f"{rec['id']}.yaml")
            counts["dev"] += 1
    from alea.bench.sources import course_adapted

    for rec in course_adapted():
        dump(rec, BENCH / "dev" / rec["family"] / f"{rec['id']}.yaml")
        counts["dev"] += 1
    test_dir = test_dir if test_dir is not None else os.environ.get("ALEA_TEST_DIR")
    if not test_dir:
        return counts  # no test output without an explicit ALEA_TEST_DIR
    root = Path(test_dir).expanduser().resolve()
    if root == ROOT or ROOT in root.parents:
        raise ValueError("ALEA_TEST_DIR must be outside the repository")
    lines = []
    for fid in parts["test"]:
        for rec in generate(fams[fid], per_family, seed):
            path = root / "generated" / fid / f"{rec['id']}.yaml"
            dump(rec, path)
            lines.append(
                f"{hashlib.sha256(path.read_bytes()).hexdigest()}  generated/{fid}/{rec['id']}.yaml"
            )
            counts["test"] += 1
    HASHES.write_text("\n".join(sorted(lines, key=lambda s: s.split()[1])) + "\n", encoding="utf-8")
    return counts


def hash_test_dir(test_dir: str) -> list[str]:
    """SHA-256 of every file under the test dir (generated + hand-made), for freeze time. Never prints content."""
    root = Path(test_dir)
    return [
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root)}"
        for p in sorted(root.rglob("*.yaml"))
    ]


def load_split(split: str, test_dir: str | None = None) -> list[dict]:
    """Records of a split. dev: from the repo; test: only from ALEA_TEST_DIR."""
    if split == "test":
        test_dir = test_dir or os.environ.get("ALEA_TEST_DIR")
        if not test_dir:
            raise RuntimeError("the test split is read only from $ALEA_TEST_DIR")
        root = Path(test_dir)
    else:
        root = BENCH / split
    return [
        yaml.safe_load(p.read_text(encoding="utf-8"))
        for p in sorted(root.rglob("*.yaml"))
        if "side" not in p.parts
    ]
