#!/usr/bin/env bash
# Download a prebuilt llama.cpp (Vulkan, Ubuntu x64) into $GOINFRE/llama.cpp. No sudo, no build.
set -euo pipefail
DEST="${LLAMA_DIR:-${GOINFRE:-/goinfre/$USER}/llama.cpp}"
TAG="${LLAMA_TAG:-b13171}"  # pinned; override with LLAMA_TAG=bNNNN
FLAVOR="${LLAMA_FLAVOR:-vulkan-x64}"  # or x64 (CPU only)
if [ -x "$DEST/llama-server" ]; then echo "llama-server already in $DEST"; exit 0; fi
mkdir -p "$DEST"
URL="https://github.com/ggml-org/llama.cpp/releases/download/$TAG/llama-$TAG-bin-ubuntu-$FLAVOR.tar.gz"
echo "downloading $URL"
curl -fL --retry 3 -o "$DEST/llama.tar.gz" "$URL"
tar -xzf "$DEST/llama.tar.gz" -C "$DEST"
rm "$DEST/llama.tar.gz"
BIN=$(find "$DEST" -name llama-server -type f | head -1)
[ -n "$BIN" ] || { echo "llama-server not found in archive"; exit 1; }
[ "$(dirname "$BIN")" = "$DEST" ] || cp -a "$(dirname "$BIN")"/. "$DEST"/
chmod +x "$DEST"/llama-* || true
"$DEST/llama-server" --version 2>&1 | head -2 || true
echo "$TAG" > "$DEST/TAG"
