"""Confirm every generated key against its independent check (brute force or Monte Carlo)."""

from __future__ import annotations

import numpy as np

from alea.bench.keys import KEYS, agrees


def check_problem(prob: dict, n: int = 10**6, seed: int = 0) -> tuple[bool, str]:
    fid, params, value = prob["family"], prob["params"], prob["answer"]["value"]
    rng = np.random.default_rng(seed)
    c = KEYS[fid][1](params, n, rng)
    if isinstance(c, dict):
        if set(c) != set(value):
            return False, f"support differs: key {sorted(value)} vs check {sorted(c)}"
        bad = [x for x in c if not agrees(value[x], c[x])]
        return (not bad), (f"values {bad} disagree" if bad else "ok")
    ok = (
        (value == "true") == bool(c.estimate)
        if prob["answer"]["type"] == "text"
        else agrees(value, c)
    )
    return ok, f"key {value} vs {c.kind} {c.estimate:.6g} ± {c.se:.2g}"
