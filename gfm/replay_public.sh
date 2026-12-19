#!/usr/bin/env bash
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$1"
out="$(realpath "$1")"
stage="$(mktemp -d "$out/.public-gfm.XXXXXX")"
trap 'rm -rf "$stage"' EXIT
"${PYTHON:-python3}" "$here/RailFlood_Lidlington_GFM_Station_Check.py" "$stage/catalogue.json" > "$stage/receipt.json"
sha256sum "$stage/catalogue.json" "$stage/receipt.json"
mv "$stage/catalogue.json" "$out/catalogue-live.json"
mv "$stage/receipt.json" "$out/receipt-live.json"
 "${PYTHON:-python3}" "$here/summarize.py" "$out/receipt-live.json" > "$out/station-table.md"
