#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$project_dir"

port="${PORT:-8000}"
venv_dir="${SYNCMYDEVICES_VENV:-$project_dir/.venv}"
if [[ ! -x "$venv_dir/bin/python" ]]; then
  python3 -m venv "$venv_dir"
fi
"$venv_dir/bin/python" -m pip install -r "$project_dir/requirements.txt"

"$venv_dir/bin/python" -m uvicorn backend.server:app --host 127.0.0.1 --port "$port" &
server_pid=$!
cleanup() { kill "$server_pid" 2>/dev/null || true; wait "$server_pid" 2>/dev/null || true; }
trap cleanup EXIT INT TERM

ready=false
for ((attempt=0; attempt<100; attempt++)); do
  if ! kill -0 "$server_pid" 2>/dev/null; then
    echo "Server failed to start; check the output above." >&2
    exit 1
  fi
  if "$venv_dir/bin/python" -c 'import sys, urllib.request; urllib.request.urlopen(sys.argv[1], timeout=1)' "http://127.0.0.1:$port/" >/dev/null 2>&1; then
    ready=true
    break
  fi
  sleep 0.1
done
if [[ "$ready" != true ]]; then
  echo "Server did not become ready." >&2
  exit 1
fi
echo "SyncMyDevices is ready:"
echo "  Enrollment:   http://127.0.0.1:$port/"
echo "  Dashboard:    http://127.0.0.1:$port/dashboard"
echo "  API docs:     http://127.0.0.1:$port/docs"
echo "  ReDoc:        http://127.0.0.1:$port/redoc"
echo "  OpenAPI JSON: http://127.0.0.1:$port/openapi.json"
echo "  Worker:       http://127.0.0.1:$port/sw.js"
echo "SQLite database: ${SYNCMYDEVICES_DB:-$project_dir/backend/syncmydevices.db}"
echo "Press Ctrl+C to stop the server."
wait "$server_pid"
