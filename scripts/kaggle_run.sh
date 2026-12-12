#!/usr/bin/env bash
# One command for a Kaggle GPU run of S1–S4: bundle the committed repo, upload it, run the notebook
# (T4, no judge), wait, download the traces, merge and report (charts in reports/<run>/).
#   bash scripts/kaggle_run.sh [model] [subset] [run-id]
#   e.g. bash scripts/kaggle_run.sh qwen35-4b-chat smoke     (~30 min)
#        bash scripts/kaggle_run.sh qwen35-4b-chat dev120    (~2-3 h)
# Needs: a Kaggle login in ~/.kaggle (access_token or kaggle.json), phone-verified (GPU + internet),
# and a clean git tree (the bundle must match a commit, which the traces record).
set -euo pipefail
cd "$(dirname "$0")/.."
MODEL=${1:-qwen35-4b-chat}; SUBSET=${2:-smoke}; RUN=${3:-kaggle-$SUBSET-$MODEL}
export UV_CACHE_DIR=${UV_CACHE_DIR:-/goinfre/$USER/.cache/uv}
kaggle() { uvx --from kaggle --with six kaggle "$@"; }

OWNER=${KAGGLE_USER:-$(kaggle datasets list --mine --csv 2>/dev/null | awk -F, 'NR>1 {split($1,a,"/"); print a[1]; exit}')}
[ -n "$OWNER" ] || { echo "set KAGGLE_USER=<your kaggle username>"; exit 1; }
SLUG=alea-eval; KERNEL="$OWNER/$SLUG"

echo "== 1/5 bundle (commit $(git rev-parse --short HEAD))"
bash scripts/kaggle_bundle.sh
sed -i "s|YOUR_KAGGLE_USERNAME|$OWNER|" kaggle/bundle/dataset-metadata.json
rm -f kaggle/bundle/COMMIT  # already inside the archive

echo "== 2/5 upload dataset $OWNER/alea-bundle"
if kaggle datasets status "$OWNER/alea-bundle" >/dev/null 2>&1; then
  kaggle datasets version -p kaggle/bundle -m "commit $(git rev-parse --short HEAD)" -q
else
  kaggle datasets create -p kaggle/bundle -q
fi
for _ in $(seq 1 60); do  # the new version must be ready before the notebook mounts it
  kaggle datasets status "$OWNER/alea-bundle" 2>/dev/null | grep -qi ready && break; sleep 10
done

echo "== 3/5 push notebook $KERNEL ($MODEL, subset $SUBSET, run $RUN)"
PUSH=kaggle/push; rm -rf "$PUSH"; mkdir -p "$PUSH"
uv run python - "$MODEL" "$SUBSET" "$RUN" "$PUSH" <<'PY'
import json, re, sys
model, subset, run, out = sys.argv[1:]
nb = json.load(open("kaggle/run_eval.ipynb"))
values = {"MODEL": model, "SHARD": "1/1", "SUBSET": subset, "RUN_ID": run}
cells = []
for c in nb["cells"]:
    src = "".join(c["source"])
    if "## Judge" in src or "'judge'" in src or "pkill" in src:
        continue  # no judge in this run: the charts only need the graded answers
    for k, v in values.items():
        src = re.sub(rf"^{k} = .*$", f"{k} = {v!r}", src, flags=re.M)
    c["source"] = src
    cells.append(c)
nb["cells"] = cells
json.dump(nb, open(f"{out}/run_eval.ipynb", "w"))
PY
cat > "$PUSH/kernel-metadata.json" <<JSON
{"id": "$KERNEL", "title": "$SLUG", "code_file": "run_eval.ipynb", "language": "python",
 "kernel_type": "notebook", "is_private": true, "enable_gpu": true, "enable_internet": true,
 "dataset_sources": ["$OWNER/alea-bundle"], "competition_sources": [], "kernel_sources": []}
JSON
out=$(kaggle kernels push -p "$PUSH" --accelerator NvidiaTeslaT4 2>&1); echo "$out"
if grep -qi "error" <<<"$out"; then  # the CLI exits 0 even when Kaggle refuses the push
  echo "push refused. If it says 'GPU session count', a GPU notebook is still running: see"
  echo "  uvx --from kaggle --with six kaggle kernels list --mine   and wait or stop it on kaggle.com"
  exit 1
fi

echo "== 4/5 waiting for the run (checks every 2 min; follow it on kaggle.com/code/$KERNEL)"
while :; do
  sleep 120
  st=$(kaggle kernels status "$KERNEL" 2>&1 || true); echo "  $(date +%T) $st"
  case "$st" in *[Cc]omplete*|*COMPLETE*) break ;; *[Ee]rror*|*ERROR*|*[Cc]ancel*) echo "run failed: see the log on Kaggle"; exit 1 ;; esac
done

echo "== 5/5 download, merge, report"
OUT=/goinfre/$USER/kaggle-out/$RUN; rm -rf "$OUT"; mkdir -p "$OUT"
kaggle kernels output "$KERNEL" -p "$OUT"
tar -xzf "$OUT"/alea-runs-*.tar.gz -C .
uv run alea eval merge "$RUN"
uv run alea eval report "$RUN"
echo "done: reports/$RUN/modes_accuracy.png and modes_outcomes.png"
