#!/usr/bin/env bash
# Kaggle (T4/P100, CUDA): prebuilt llama.cpp, uv, the model GGUF, then llama-server with 4 slots.
# Usage (from the notebook): bash kaggle/setup.sh qwen35-9b|gpt-oss-20b|qwen35-4b|qwen35-4b-chat
set -euo pipefail
MODEL="${1:-qwen35-9b}"
W=/kaggle/working
TAG="${LLAMA_TAG:-b13171}"
export ALEA_MODELS_DIR="$W/models"
mkdir -p "$W/llama" "$ALEA_MODELS_DIR"

if [ ! -x "$W/llama/llama-server" ]; then
  for f in "llama-$TAG-bin-ubuntu-cuda-12.8-x64.tar.gz" "cudart-llama-$TAG-bin-ubuntu-cuda-12.8-x64.tar.gz"; do
    curl -fL --retry 3 -o "$W/$f" "https://github.com/ggml-org/llama.cpp/releases/download/$TAG/$f"
    tar -xzf "$W/$f" -C "$W/llama" && rm "$W/$f"
  done
  BIN=$(find "$W/llama" -name llama-server -type f | head -1)
  [ "$(dirname "$BIN")" = "$W/llama" ] || cp -a "$(dirname "$BIN")"/. "$W/llama"/
fi
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"

case "$MODEL" in
  qwen35-4b|qwen35-4b-chat) REPO=unsloth/Qwen3.5-4B-GGUF;  FILE=Qwen3.5-4B-Q4_K_M.gguf ;;
  qwen35-9b)   REPO=unsloth/Qwen3.5-9B-GGUF;  FILE=Qwen3.5-9B-Q4_K_M.gguf ;;
  gpt-oss-20b) REPO=ggml-org/gpt-oss-20b-GGUF; FILE=gpt-oss-20b-MXFP4.gguf ;;
  *) echo "unknown model $MODEL"; exit 1 ;;
esac
if [ ! -s "$ALEA_MODELS_DIR/$FILE" ]; then
  curl -fL --retry 5 -o "$ALEA_MODELS_DIR/$FILE" "https://huggingface.co/$REPO/resolve/main/$FILE"
fi
[ -s "$ALEA_MODELS_DIR/$FILE.sha256" ] || sha256sum "$ALEA_MODELS_DIR/$FILE" | cut -d' ' -f1 > "$ALEA_MODELS_DIR/$FILE.sha256"
echo "model sha256: $(cat "$ALEA_MODELS_DIR/$FILE.sha256")"

# 4 slots x 16384 tokens each (same per-request context as the configs)
nvidia-smi --query-gpu=name,driver_version --format=csv,noheader || true
start_server() {
  pkill -x llama-server || true; sleep 2
  LD_LIBRARY_PATH="$1:${LD_LIBRARY_PATH:-}" nohup "$1/llama-server" -m "$ALEA_MODELS_DIR/$FILE" \
    -c 65536 -np 4 -ngl 99 --jinja --temp 0 --seed 0 --host 127.0.0.1 --port 8080 > "$W/llama-server.log" 2>&1 &
  for i in $(seq 1 180); do curl -s 127.0.0.1:8080/health | grep -q ok && break; sleep 2; done
  curl -s 127.0.0.1:8080/health; echo
  grep -E "CUDA|offloaded" "$W/llama-server.log" | head -5
  grep -qE "offloaded [1-9][0-9]*/[0-9]+ layers to GPU" "$W/llama-server.log"
}
# A CPU run takes ~10-30 min per problem and S3/S4 time out. The prebuilt CUDA 12.8 binary falls back to
# the CPU when the image's driver is older; then build llama-server against the image's own CUDA (~10 min).
if ! start_server "$W/llama"; then
  echo "prebuilt llama-server is not using the GPU; building from source for T4/P100"
  tail -15 "$W/llama-server.log"
  if [ ! -x "$W/llama-src/build/bin/llama-server" ]; then
    git clone --depth 1 --branch "$TAG" https://github.com/ggml-org/llama.cpp "$W/llama-src"
    export PATH="/usr/local/cuda/bin:$PATH"
    cmake -S "$W/llama-src" -B "$W/llama-src/build" -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES="60;75" \
      -DBUILD_SHARED_LIBS=OFF -DLLAMA_CURL=OFF -DCMAKE_BUILD_TYPE=Release > "$W/llama-build.log" 2>&1
    cmake --build "$W/llama-src/build" --target llama-server -j "$(nproc)" >> "$W/llama-build.log" 2>&1 \
      || { tail -30 "$W/llama-build.log"; exit 1; }
  fi
  if ! start_server "$W/llama-src/build/bin"; then
    echo "llama-server is still not using the GPU. Last log lines:"; tail -30 "$W/llama-server.log"; exit 1
  fi
fi
T0=$(date +%s.%N)
curl -s 127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"user","content":"Count from 1 to 60."}],"max_tokens":128,"chat_template_kwargs":{"enable_thinking":false}}' >/dev/null
echo "speed check: 128 tokens in $(python3 -c "print(round($(date +%s.%N) - $T0, 1))") s (healthy T4: under ~6 s)"
