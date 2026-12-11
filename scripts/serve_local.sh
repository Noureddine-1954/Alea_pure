#!/usr/bin/env bash
# Start llama-server with the local 4B (Vulkan, all layers on the 4 GB GPU, ctx 8192).
# Never run it together with the full test suite (7.7 GB RAM).
set -euo pipefail
LLAMA="${LLAMA_DIR:-/goinfre/$USER/llama.cpp}"
MODEL="${MODELS_DIR:-/goinfre/$USER/models}/${MODEL_4B_FILE:-Qwen3.5-4B-Q4_K_M.gguf}"
[ -x "$LLAMA/llama-server" ] || { echo "run 'make llama' first"; exit 1; }
[ -s "$MODEL" ] || { echo "run 'make model-4b' first"; exit 1; }
export LD_LIBRARY_PATH="$LLAMA:${LD_LIBRARY_PATH:-}"
exec nice "$LLAMA/llama-server" -m "$MODEL" -c "${CTX:-8192}" -ngl "${NGL:-99}" \
  --host 127.0.0.1 --port "${PORT:-8080}" --jinja --temp 0 --seed 0 -np 1 ${LLAMA_EXTRA:-}
