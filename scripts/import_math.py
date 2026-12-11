"""Import a sample of MATH "Counting & Probability" (MIT license, Hendrycks et al. 2021) as the external set.

License checked 2026-12-11: github.com/hendrycks/math LICENSE = MIT; HF EleutherAI/hendrycks_math tag license:mit.
Usage: uv run python scripts/import_math.py [--n 150] [--seed 0]
Writes bench/v1/external/math/<id>.yaml. Answers are the dataset's own \\boxed{} values (not computed here).
"""

from __future__ import annotations

import argparse
import json
import random
import re
import urllib.request
from pathlib import Path

import yaml

URL = "https://datasets-server.huggingface.co/rows?dataset=EleutherAI/hendrycks_math&config=counting_and_probability&split=test&offset={o}&length=100"
OUT = Path(__file__).resolve().parents[1] / "bench" / "v1" / "external" / "math"


def boxed(solution: str) -> str | None:
    i = solution.rfind("\\boxed{")
    if i < 0:
        return None
    depth, j = 0, i + len("\\boxed{")
    for k in range(j, len(solution)):
        if solution[k] == "{":
            depth += 1
        elif solution[k] == "}":
            if depth == 0:
                return solution[j:k]
            depth -= 1
    return None


def to_value(ans: str) -> tuple[str, str] | None:
    """LaTeX answer -> (type, value) when it is a plain integer or fraction; None otherwise (skipped)."""
    a = ans.replace("\\!", "").replace(",", "").replace("\\$", "").strip()
    a = re.sub(r"\\[dt]?frac\{(-?\d+)\}\{(\d+)\}", r"\1/\2", a)
    if re.fullmatch(r"-?\d+", a):
        return "integer", a
    if re.fullmatch(r"-?\d+/\d+", a):
        return "rational", a
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=150)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()
    rows: list[dict] = []
    while True:
        page = json.load(urllib.request.urlopen(URL.format(o=len(rows)), timeout=60))
        rows += [r["row"] for r in page["rows"]]
        if not page["rows"] or len(rows) >= page["num_rows_total"]:
            break
    usable = []
    for r in rows:
        v = to_value(boxed(r["solution"]) or "")
        if v:
            usable.append((r, v))
    random.Random(args.seed).shuffle(usable)
    OUT.mkdir(parents=True, exist_ok=True)
    for i, (r, (typ, val)) in enumerate(usable[: args.n], 1):
        rec = {
            "id": f"math-cp-{i:03d}",
            "family": "math-cp",
            "chapter": 2 if "probab" in r["problem"].lower() else 1,
            "lang": "en",
            "statement": r["problem"],
            "expected_status": "answered",
            "answer": {"type": typ, "value": val},
            "tolerance": "exact",
            "source": "MATH",
            "params": {"level": r.get("level"), "type": r.get("type")},
        }
        (OUT / f"{rec['id']}.yaml").write_text(
            yaml.safe_dump(rec, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8"
        )
    print(
        json.dumps(
            {
                "rows": len(rows),
                "integer_or_fraction": len(usable),
                "written": min(args.n, len(usable)),
            }
        )
    )


if __name__ == "__main__":
    main()
