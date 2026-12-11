#!/usr/bin/env bash
# Pack the committed repo (no runs, no models, no secrets) for the Kaggle notebook's input dataset.
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=kaggle/bundle
mkdir -p "$OUT"
git diff --quiet && git diff --cached --quiet || { echo "commit your changes first: the bundle must match a commit"; exit 1; }
git rev-parse HEAD > "$OUT/COMMIT"
git archive --format=tar HEAD > "$OUT/alea.tar"
tar -rf "$OUT/alea.tar" -C "$OUT" COMMIT
gzip -f "$OUT/alea.tar" && mv "$OUT/alea.tar.gz" "$OUT/alea.tar.gz"
cat > "$OUT/dataset-metadata.json" <<JSON
{"title": "alea-bundle", "id": "YOUR_KAGGLE_USERNAME/alea-bundle", "licenses": [{"name": "other"}]}
JSON
echo "wrote $OUT/alea.tar.gz ($(du -h "$OUT/alea.tar.gz" | cut -f1)) for commit $(cat "$OUT/COMMIT")"
echo "upload: kaggle datasets create -p $OUT   (or the web UI: New Dataset -> upload alea.tar.gz)"
