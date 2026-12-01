#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
  echo ""
  echo "Stopping CosmoHunt servers..."
  if [[ -n "$FRONTEND_PID" ]] && kill -0 "$FRONTEND_PID" 2>/dev/null; then
    kill "$FRONTEND_PID" 2>/dev/null || true
    wait "$FRONTEND_PID" 2>/dev/null || true
  fi
  if [[ -n "$BACKEND_PID" ]] && kill -0 "$BACKEND_PID" 2>/dev/null; then
    kill "$BACKEND_PID" 2>/dev/null || true
    wait "$BACKEND_PID" 2>/dev/null || true
  fi
  echo "CosmoHunt stopped."
}

trap cleanup SIGINT SIGTERM EXIT

echo "Starting FastAPI backend on http://127.0.0.1:8000 ..."
(
  cd "$ROOT_DIR/backend"
  exec ../.venv/bin/uvicorn main:app --host 127.0.0.1 --port 8000
) &
BACKEND_PID=$!

echo "Starting Vite frontend on http://localhost:5173 ..."
(
  cd "$ROOT_DIR/frontend"
  exec npm run dev -- --port 5173
) &
FRONTEND_PID=$!

sleep 2

echo "Opening http://localhost:5173 in Chrome ..."
if command -v open >/dev/null 2>&1; then
  open -a "Google Chrome" "http://localhost:5173" 2>/dev/null || open "http://localhost:5173"
elif command -v xdg-open >/dev/null 2>&1; then
  xdg-open "http://localhost:5173"
fi

echo "CosmoHunt is running. Press Ctrl+C to stop both servers."
wait "$BACKEND_PID" "$FRONTEND_PID"
