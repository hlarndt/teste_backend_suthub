#!/usr/bin/env bash
set -euo pipefail

if [ -f ".env" ]; then
  export $(grep -v '^#' .env | xargs -0 -r) 2>/dev/null || export $(grep -v '^#' .env | xargs) || true
fi

RUN_MODE="${RUN_MODE:-local}"

case "$RUN_MODE" in
  local)
    echo "[run] Starting LOCAL stack with Docker Compose (API + Worker + Redis + Mongo)..."
    docker compose up --build
    ;;
  aws)
    echo "[run] Starting AWS SAM local API..."
    cd aws-sam
    if [ -f ".env" ]; then
      export $(grep -v '^#' .env | xargs -0 -r) 2>/dev/null || export $(grep -v '^#' .env | xargs) || true
    fi
    sam build
    sam local start-api
    ;;
  *)
    echo "[run] Invalid RUN_MODE: $RUN_MODE (use 'local' or 'aws')"
    exit 1
    ;;
esac
