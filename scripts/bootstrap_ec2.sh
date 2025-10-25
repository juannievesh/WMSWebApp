#!/usr/bin/env bash
set -euo pipefail

# This script bootstraps a fresh EC2 host with the WMS app running via systemd on :8080
# Idempotent: safe to re-run.

APP_NAME="wms"
APP_DIR="/opt/${APP_NAME}"
REPO_DIR="$(pwd)"
USER_SVC="${APP_NAME}"
PYTHON_BIN="python3"
PORT="${PORT:-8080}"

echo "[1/8] Installing system dependencies..."
if command -v apt-get >/dev/null 2>&1; then
  sudo apt-get update -y
  sudo apt-get install -y ${PYTHON_BIN} ${PYTHON_BIN}-venv ${PYTHON_BIN}-dev build-essential libpq-dev
elif command -v yum >/dev/null 2>&1; then
  sudo yum update -y
  sudo yum install -y ${PYTHON_BIN} ${PYTHON_BIN}-devel gcc postgresql-devel
  # Ensure venv module is available
  if ! ${PYTHON_BIN} -m venv --help >/dev/null 2>&1; then
    sudo ${PYTHON_BIN} -m ensurepip --upgrade || true
  fi
else
  echo "Unsupported package manager. Install Python 3.11+ and dependencies manually." >&2
  exit 1
fi

echo "[2/8] Creating application directory at ${APP_DIR}..."
sudo mkdir -p "${APP_DIR}"
sudo chown -R "$USER":"$USER" "${APP_DIR}"

echo "[3/8] Creating virtualenv..."
${PYTHON_BIN} -m venv "${APP_DIR}/venv"
source "${APP_DIR}/venv/bin/activate"
pip install --upgrade pip wheel

echo "[4/8] Installing requirements..."
pip install -r "${REPO_DIR}/requirements.txt"

echo "[5/8] Copying project files..."
rsync -a --delete --exclude venv --exclude .git "${REPO_DIR}/" "${APP_DIR}/app/"

echo "[6/8] Environment file..."
if [ -f "${REPO_DIR}/.env" ]; then
  cp "${REPO_DIR}/.env" "${APP_DIR}/app/.env"
elif [ ! -f "${APP_DIR}/app/.env" ]; then
  cp "${APP_DIR}/app/.env.example" "${APP_DIR}/app/.env"
fi

cd "${APP_DIR}/app"

echo "[7/8] Django migrations and static..."
"${APP_DIR}/venv/bin/python" manage.py migrate --noinput
"${APP_DIR}/venv/bin/python" manage.py collectstatic --noinput

echo "[8/8] Installing systemd service..."
SERVICE_PATH="/etc/systemd/system/${USER_SVC}.service"
sudo tee "${SERVICE_PATH}" >/dev/null <<SERVICE
[Unit]
Description=WMS Gunicorn Service
After=network.target

[Service]
User=${USER}
WorkingDirectory=${APP_DIR}/app
EnvironmentFile=${APP_DIR}/app/.env
ExecStart=${APP_DIR}/venv/bin/gunicorn wms_project.wsgi:application --bind 0.0.0.0:${PORT} --workers 3 --timeout 30
Restart=always
RestartSec=5
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
SERVICE

sudo systemctl daemon-reload
sudo systemctl enable ${USER_SVC}
sudo systemctl restart ${USER_SVC}
sudo systemctl status ${USER_SVC} --no-pager || true

echo "Bootstrap finished. Healthcheck: curl http://<IP>:${PORT}/healthz"

