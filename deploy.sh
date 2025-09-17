#!/usr/bin/env bash
set -euo pipefail

if [ -f ".env" ]; then
  export $(grep -v '^#' .env | xargs -0 -r) 2>/dev/null || export $(grep -v '^#' .env | xargs) || true
fi

RUN_MODE="${RUN_MODE:-local}"

if [ "$RUN_MODE" != "aws" ]; then
  echo "[deploy] RUN_MODE is '$RUN_MODE'. Set RUN_MODE=aws in .env to deploy the serverless stack."
  exit 1
fi

cd aws-sam
if [ -f ".env" ]; then
  export $(grep -v '^#' .env | xargs -0 -r) 2>/dev/null || export $(grep -v '^#' .env | xargs) || true
fi

sam build
sam deploy --guided --parameter-overrides BasicAuthUser=${BASIC_AUTH_USER:-admin} BasicAuthPass=${BASIC_AUTH_PASS:-admin123}
