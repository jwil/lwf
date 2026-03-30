#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "usage: $0 <bbox> <output_path>" >&2
  exit 2
fi

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OVERTURE_BIN="${LWF_OVERTURE_DIRECT_EXECUTABLE:-$ROOT_DIR/.venv/bin/overturemaps}"
SCRIPT_BIN="${LWF_SCRIPT_EXECUTABLE:-/usr/bin/script}"

if [[ ! -x "$OVERTURE_BIN" ]]; then
  echo "overturemaps executable not found: $OVERTURE_BIN" >&2
  exit 127
fi

if [[ ! -x "$SCRIPT_BIN" ]]; then
  echo "script executable not found: $SCRIPT_BIN" >&2
  exit 127
fi

exec /bin/zsh -lc \
  "\"$SCRIPT_BIN\" -q /dev/null \"$OVERTURE_BIN\" download --no-stac --bbox=\"$1\" -f geojson --type=building > \"$2\""
