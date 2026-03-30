#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="$ROOT_DIR/.venv"
TOOLS_DIR="$ROOT_DIR/.tools/bin"

install_uv() {
  mkdir -p "$TOOLS_DIR"
  curl -LsSf https://astral.sh/uv/install.sh | env UV_UNMANAGED_INSTALL="$TOOLS_DIR" sh
}

if [[ ! -x "$TOOLS_DIR/uvx" ]]; then
  install_uv
fi

export PATH="$TOOLS_DIR:$PATH"
export LWF_OVERTURE_CLI_EXECUTABLE="${LWF_OVERTURE_CLI_EXECUTABLE:-$VENV_DIR/bin/overturemaps}"
export LWF_OVERTURE_UVX_EXECUTABLE="${LWF_OVERTURE_UVX_EXECUTABLE:-$TOOLS_DIR/uvx}"
export LWF_OVERTURE_DIRECT_EXECUTABLE="${LWF_OVERTURE_DIRECT_EXECUTABLE:-$VENV_DIR/bin/overturemaps}"

if [[ ! -d "$VENV_DIR" ]]; then
  python3 -m venv "$VENV_DIR"
fi

"$VENV_DIR/bin/pip" install -r "$ROOT_DIR/requirements.txt"

if [[ ! -d "$ROOT_DIR/web/node_modules" ]]; then
  (cd "$ROOT_DIR/web" && npm install)
fi

cleanup() {
  if [[ -n "${API_PID:-}" ]]; then
    kill "$API_PID" >/dev/null 2>&1 || true
  fi
  if [[ -n "${WEB_PID:-}" ]]; then
    kill "$WEB_PID" >/dev/null 2>&1 || true
  fi
}

trap cleanup EXIT INT TERM

(
  cd "$ROOT_DIR"
  . "$VENV_DIR/bin/activate"
  exec uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
) &
API_PID=$!

(
  cd "$ROOT_DIR/web"
  exec npm run dev -- --host 127.0.0.1 --port 5173
) &
WEB_PID=$!

echo "API: http://localhost:8000"
echo "Web: http://localhost:5173"
echo "Overture CLI: $LWF_OVERTURE_CLI_EXECUTABLE"

wait "$API_PID" "$WEB_PID"
