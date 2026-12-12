#!/usr/bin/env bash
# Start llama-server with the local 4B (Vulkan, all layers on the 4 GB GPU, ctx 16384).
# Started automatically by the app when a local model is chosen.
set -euo pipefail
LLAMA="${LLAMA_DIR:-${GOINFRE:-/goinfre/$USER}/llama.cpp}"
# GGUF overrides the default 4B outright, so a smaller model can be served on another PORT.
MODEL="${GGUF:-${MODELS_DIR:-${GOINFRE:-/goinfre/$USER}/models}/${MODEL_4B_FILE:-Qwen3.5-4B-Q4_K_M.gguf}}"
[ -x "$LLAMA/llama-server" ] || { echo "run 'make install' first"; exit 1; }
[ -s "$MODEL" ] || { echo "model file missing: $MODEL (run 'make install')"; exit 1; }
export LD_LIBRARY_PATH="$LLAMA:${LD_LIBRARY_PATH:-}"
exec nice "$LLAMA/llama-server" -m "$MODEL" -c "${CTX:-16384}" -ngl "${NGL:-99}" \
  --host 127.0.0.1 --port "${PORT:-8080}" --jinja --temp 0 --seed 0 -np 1 ${LLAMA_EXTRA:-}
