"""Fixed dev subsets: smoke (20) and dev120. Written once to bench/v1/subsets.yaml."""

from __future__ import annotations

import random
from collections import defaultdict

import yaml

from alea.bench.split import load_split
from alea.eval.runner import SUBSETS


def make_subsets(seed: int = 7) -> dict[str, list[str]]:
    probs = load_split("dev")
    by_fam: dict[str, list[dict]] = defaultdict(list)
    for p in probs:
        by_fam[p["family"]].append(p)
    rng = random.Random(seed)
    fams = sorted(by_fam)
    # smoke: the paper's dice example + 19 families, one problem each (course-adapted first)
    smoke = (
        ["ch4-game-variance-c032"]
        if any(p["id"] == "ch4-game-variance-c032" for p in probs)
        else []
    )
    for f in rng.sample([f for f in fams if f != "ch4-game-variance"], 19):
        ps = sorted(by_fam[f], key=lambda p: (p["source"] != "course-adapted", p["id"]))
        smoke.append(ps[0]["id"])
    # dev120: up to 4 per family, round-robin until 120
    dev120: list[str] = []
    pools = {f: sorted(by_fam[f], key=lambda p: p["id"]) for f in fams}
    while len(dev120) < 120 and any(pools.values()):
        for f in fams:
            if pools[f] and len(dev120) < 120:
                dev120.append(pools[f].pop(rng.randrange(len(pools[f])))["id"])
    return {"smoke": smoke, "dev120": sorted(dev120)}


def write() -> dict[str, list[str]]:
    s = make_subsets()
    SUBSETS.write_text(yaml.safe_dump(s, sort_keys=False), encoding="utf-8")
    return s
