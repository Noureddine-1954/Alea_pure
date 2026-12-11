#!/usr/bin/env bash
# Run a command with the local llama-server up: reuse one already on $PORT, else start it and stop it on exit.
set -euo pipefail
PORT="${PORT:-8080}"
up() { curl -sf "127.0.0.1:$PORT/health" >/dev/null; }
if ! up; then
  LOG="${GOINFRE:-/goinfre/$USER}/llama-server.log"
  bash "$(dirname "$0")/serve_local.sh" >"$LOG" 2>&1 &
  PID=$!
  trap 'kill $PID 2>/dev/null || true' EXIT INT TERM
  echo "starting llama-server (log: $LOG)..."
  for _ in $(seq 1 120); do up && break; kill -0 $PID 2>/dev/null || { tail -5 "$LOG"; exit 1; }; sleep 1; done
  up || { echo "llama-server not ready after 120 s, see $LOG"; exit 1; }
fi
"$@"
