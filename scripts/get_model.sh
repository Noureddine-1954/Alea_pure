#!/usr/bin/env bash
# Download the local model GGUF into $GOINFRE/models and record its SHA-256.
set -euo pipefail
DEST="${MODELS_DIR:-/goinfre/$USER/models}"
REPO="${MODEL_4B_REPO:-unsloth/Qwen3.5-4B-GGUF}"
FILE="${MODEL_4B_FILE:-Qwen3.5-4B-Q4_K_M.gguf}"
mkdir -p "$DEST"
if [ ! -s "$DEST/$FILE" ] || [ -f "$DEST/$FILE.part" ]; then
  curl -fL --retry 5 -C - -o "$DEST/$FILE.part" "https://huggingface.co/$REPO/resolve/main/$FILE"
  mv "$DEST/$FILE.part" "$DEST/$FILE"
fi
[ -s "$DEST/$FILE.sha256" ] || sha256sum "$DEST/$FILE" | cut -d' ' -f1 > "$DEST/$FILE.sha256"
echo "$DEST/$FILE sha256=$(cat "$DEST/$FILE.sha256")"
