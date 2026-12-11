"""Resumable, sharded, parallel evaluation runner. One JSONL line per (problem, setting)."""

from __future__ import annotations

import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import yaml

from alea import ROOT
from alea.agent.config import model_config, setting_config
from alea.agent.loop import make_adapter, solve
from alea.agent.trace import commit, model_sha256
from alea.bench.side import load_side
from alea.bench.split import load_split

RUNS = ROOT / "runs"
SUBSETS = ROOT / "bench" / "v1" / "subsets.yaml"


def select(split: str, subset: str | None) -> list[dict]:
    probs = load_split(split)
    if subset:
        ids = yaml.safe_load(SUBSETS.read_text(encoding="utf-8"))[subset]
        by = {p["id"]: p for p in probs}
        missing = [i for i in ids if i not in by]
        if missing:
            raise ValueError(f"subset {subset}: unknown ids {missing[:5]}")
        probs = [by[i] for i in ids]
    return probs


def problem_index(split: str) -> dict[str, dict]:
    problems = load_split(split)
    if split == "dev":
        problems.extend(load_side())
    return {p["id"]: p for p in problems}


def shard_of(items: list[dict], shard: str | None) -> list[dict]:
    if not shard:
        return items
    k, n = (int(x) for x in shard.split("/"))
    if not 1 <= k <= n:
        raise ValueError(f"shard must be k/n with 1 <= k <= n, got {shard}")
    return [p for i, p in enumerate(items) if i % n == k - 1]


def out_path(run_id: str, model: str, setting: str, shard: str | None) -> Path:
    tag = shard.replace("/", "of") if shard else "all"
    return RUNS / run_id / model / setting / f"shard-{tag}.jsonl"


def done_ids(run_id: str, model: str, setting: str) -> set[str]:
    """Problem ids already finished in ANY shard file of this run/model/setting (resume)."""
    out = set()
    for f in (RUNS / run_id / model / setting).glob("shard-*.jsonl"):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                out.add(json.loads(line)["problem_id"])
    return out


def estimate(model: str, n: int, workers: int) -> float:
    """Seconds, from earlier traces of this model (mean seconds per problem), else the config's guess."""
    secs = []
    for f in RUNS.glob(f"*/{model}/*/shard-*.jsonl"):
        for line in f.read_text(encoding="utf-8").splitlines()[-200:]:
            if line.strip():
                secs.append(json.loads(line)["seconds"])
    per = sum(secs) / len(secs) if secs else model_config(model).get("est_s_per_problem", 60)
    return per * n / max(1, workers)


def run(
    model: str,
    setting: str,
    split: str = "dev",
    subset: str | None = None,
    run_id: str = "dev",
    shard: str | None = None,
    workers: int = 1,
    limit: int | None = None,
    adapter: Any = None,
    echo=print,
) -> dict[str, Any]:
    mcfg, scfg = model_config(model), setting_config(setting)
    items = shard_of(select(split, subset), shard)
    if limit:
        items = items[:limit]
    done = done_ids(run_id, model, setting)
    todo = [p for p in items if p["id"] not in done]
    path = out_path(run_id, model, setting, shard)
    path.parent.mkdir(parents=True, exist_ok=True)
    meta = {
        "run_id": run_id,
        "model": model,
        "setting": setting,
        "split": split,
        "subset": subset,
        "shard": shard,
        "commit": commit(),
        "model_sha256": model_sha256(mcfg.get("gguf")),
        "seed": mcfg.get("seed", 0),
        "config": {"model": mcfg, "setting": scfg},
        "started": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    (path.parent / f"meta-{path.stem}.json").write_text(
        json.dumps(meta, indent=1, default=str), encoding="utf-8"
    )
    echo(
        f"{model}/{setting}: {len(items)} problems, {len(items) - len(todo)} already done, {len(todo)} to run; "
        f"estimate {estimate(model, len(todo), workers) / 60:.1f} min"
    )
    adapter = adapter or make_adapter(mcfg)
    fig_dir = path.parent / "figures"

    def one(p: dict) -> dict:
        rec = solve(
            p["statement"],
            mcfg,
            scfg,
            p.get("lang", "fr"),
            adapter=adapter,
            problem_id=p["id"],
            fig_dir=fig_dir,
        )
        rec.pop("messages", None) if mcfg.get("drop_messages") else None
        rec["run_id"], rec["split"] = run_id, split
        return rec

    n_ok = 0
    with ThreadPoolExecutor(max_workers=workers) as pool, path.open("a", encoding="utf-8") as f:
        futs = {pool.submit(one, p): p for p in todo}
        for i, fut in enumerate(as_completed(futs), 1):
            rec = fut.result()
            f.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
            f.flush()
            n_ok += rec["status"] != "error"
            echo(
                f"  [{i}/{len(todo)}] {rec['problem_id']}: {rec['status']} ({rec['seconds']:.0f} s)"
            )
    return {"path": str(path), "ran": len(todo), "non_error": n_ok}
