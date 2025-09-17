#!/usr/bin/env bash
set -euo pipefail

if [ -f ".env" ]; then
  export $(grep -v '^#' .env | xargs -0 -r) 2>/dev/null || export $(grep -v '^#' .env | xargs) || true
fi

RUN_MODE="${RUN_MODE:-local}"

case "$RUN_MODE" in
  local)
    echo "[test] Running pytest against LOCAL codebase (needs Mongo & Redis)."
    docker compose up -d mongo redis
    pip install -r requirements.txt
    pytest -q
    ;;
  aws)
    echo "[test] No integrated AWS tests wired. You can curl the 'sam local' API or use Postman."
    echo "       Tip: RUN_MODE=aws ./run.sh then curl http://127.0.0.1:3000"
    ;;
  *)
    echo "[test] Invalid RUN_MODE: $RUN_MODE (use 'local' or 'aws')"
    exit 1
    ;;
esac
