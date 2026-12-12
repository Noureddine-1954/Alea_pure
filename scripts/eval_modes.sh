#!/bin/bash
# All four modes (S1 model only → S4 tools + course) on the same problems, then the report with
# its charts (reports/<run>/modes_accuracy.png, modes_outcomes.png). Resumable: rerun to continue.
#   bash scripts/eval_modes.sh [model] [run-id] [subset]
# Infrastructure failures (rate limit, timeout, connection, 5xx) are not model outputs: they are
# moved to infra_errors.jsonl beside the shard (kept) and those problems are run again, up to 5
# passes. Every other failure (bad answer, no final block, rejected tool call) stays in the results.
set -u
cd "$(dirname "$0")/.." || exit 1
M=${1:-groq-gpt-oss-120b}; RUN=${2:-modes-$M}; SUBSET=${3:-smoke}
for pass in 1 2 3 4 5; do
  echo "=== pass $pass $(date +%T)"
  for s in s1 s2 s3 s4; do
    nice uv run alea eval run --model "$M" --setting $s --split dev --subset "$SUBSET" --run-id "$RUN"
  done
  moved=$(uv run python - "$RUN" "$M" <<'PY'
import json, sys
from pathlib import Path
root = Path("runs") / sys.argv[1] / sys.argv[2]
INFRA = ("RateLimitError", "APITimeoutError", "APIConnectionError", "InternalServerError", "ServiceUnavailable")
n = 0
for f in root.glob("s*/shard-*.jsonl"):
    keep, drop = [], []
    for line in f.read_text(encoding="utf-8").splitlines():
        if line.strip():
            (drop if any(k in (json.loads(line).get("error") or "") for k in INFRA) else keep).append(line)
    if drop:
        with (f.parent / "infra_errors.jsonl").open("a", encoding="utf-8") as g:
            g.write("\n".join(drop) + "\n")
        f.write_text("".join(line + "\n" for line in keep), encoding="utf-8")
        n += len(drop)
print(n)
PY
)
  echo "infra failures moved aside: $moved"
  if [ "$moved" = "0" ]; then break; fi
  if grep -qs "tokens per day" runs/"$RUN"/"$M"/s*/infra_errors.jsonl && [ "$pass" -ge 2 ]; then
    echo "daily token limit reached: rerun this script later (it resumes)"; exit 2
  fi
  sleep 60
done
uv run alea eval report "$RUN" && echo "report: reports/$RUN/"
