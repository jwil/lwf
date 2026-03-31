#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="$ROOT_DIR/.venv"
TOOLS_DIR="$ROOT_DIR/.tools/bin"
API_URL="http://127.0.0.1:8000/health"
WEB_URL="http://127.0.0.1:5173/"

stop_stale_processes() {
  pkill -9 -f "uvicorn app.main:app" >/dev/null 2>&1 || true
  pkill -9 -f "vite --host 127.0.0.1" >/dev/null 2>&1 || true
}

wait_for_url() {
  local url="$1"
  local label="$2"
  local attempt

  for attempt in {1..30}; do
    if curl -fsS "$url" >/dev/null 2>&1; then
      echo "$label is ready at $url"
      return 0
    fi
    sleep 1
  done

  echo "$label failed to become ready at $url" >&2
  return 1
}

install_uv() {
  mkdir -p "$TOOLS_DIR"
  curl -LsSf https://astral.sh/uv/install.sh | env UV_UNMANAGED_INSTALL="$TOOLS_DIR" sh
}

if [[ ! -x "$TOOLS_DIR/uvx" ]]; then
  install_uv
fi

export PATH="$TOOLS_DIR:$PATH"
export LWF_OVERTURE_CLI_EXECUTABLE="$ROOT_DIR/scripts/overture_download.sh"
export LWF_OVERTURE_UVX_EXECUTABLE="$TOOLS_DIR/uvx"
export LWF_OVERTURE_DIRECT_EXECUTABLE="$VENV_DIR/bin/overturemaps"

if [[ ! -d "$VENV_DIR" ]]; then
  python3 -m venv "$VENV_DIR"
fi

"$VENV_DIR/bin/pip" install -r "$ROOT_DIR/requirements.txt"

if [[ ! -d "$ROOT_DIR/web/node_modules" ]]; then
  (cd "$ROOT_DIR/web" && npm install)
fi

stop_stale_processes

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
  exec uvicorn app.main:app --host 127.0.0.1 --port 8000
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

wait_for_url "$API_URL" "Backend health"
wait_for_url "$WEB_URL" "Frontend"

wait "$API_PID" "$WEB_PID"
