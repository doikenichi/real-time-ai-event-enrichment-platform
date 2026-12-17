#!/usr/bin/env bash
# Runs the real ingest-api on http://localhost:8000 (or the port you give) until Ctrl+C.
#   bash challenges/day-007/run-ingest-api.sh [PORT]
# It has no dependencies to check yet, so /readyz answers 200 as soon as it is up.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
exec uv run --package ingest-api --with uvicorn python -c "
import sys, uvicorn
from ingest_api.app import create_app
uvicorn.run(create_app([]), port=int(sys.argv[1]), log_level='warning')" "${1:-8000}"
