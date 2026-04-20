#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="${ROOT_DIR}/.venv"

# Always execute from project root so reload paths and .env resolution are stable.
cd "${ROOT_DIR}"

# Prefer parameters from local .env when available.
if [[ -f "${ROOT_DIR}/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "${ROOT_DIR}/.env"
  set +a
fi

APP_PORT="${PROJECT_PORT:-8000}"

if [[ ! -d "${VENV_DIR}" ]]; then
  python3 -m venv "${VENV_DIR}"
fi

# shellcheck disable=SC1091
source "${VENV_DIR}/bin/activate"

pip install --upgrade pip >/dev/null
pip install -r "${ROOT_DIR}/requirements.txt" >/dev/null

# Stop previous instance bound to the target port (if any) before starting.
if command -v lsof >/dev/null 2>&1; then
  PORT_PIDS="$(lsof -tiTCP:"${APP_PORT}" -sTCP:LISTEN 2>/dev/null || true)"
  if [[ -n "${PORT_PIDS}" ]]; then
    kill ${PORT_PIDS} 2>/dev/null || true
  fi
fi

# Fallback for cases where lsof is unavailable or process is not listed yet.
pkill -f "uvicorn app.main:app --host 0.0.0.0 --port ${APP_PORT}" 2>/dev/null || true

# Additional fallback to ensure any listener on the same port is terminated.
if command -v fuser >/dev/null 2>&1; then
  fuser -k "${APP_PORT}/tcp" >/dev/null 2>&1 || true
fi

exec uvicorn app.main:app --host 0.0.0.0 --port "${APP_PORT}" --reload
