#!/usr/bin/env bash
# Day 009: the live home page, for the exploratory session. Two terminals, one command each.
#
#   bash challenges/day-009/stack.sh web           # terminal 1: the dashboard on http://localhost:3000
#   bash challenges/day-009/stack.sh api [MODE]    # terminal 2: ingest-api on http://localhost:8000
#
# MODE changes how ingest-api answers its readiness probe (/readyz), so you can vary the
# environment without writing code. Stop it with Ctrl+C, then start it again in another mode.
#   ready      every check passes at once (the default)
#   slow       the check takes 0.6 s, inside ingest-api's 0.8 s budget
#   stalled    the check takes 5 s, longer than ingest-api's budget
#   not-ready  the check answers "not ready"
# "Down" needs no mode: stop the api with Ctrl+C and leave it stopped.
#
# The dashboard reads no INGEST_API_URL here, so it uses its default address. Run from anywhere
# in the repo. Only synthetic data; nothing leaves your machine (ADR-0007).
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

case "${1:-}" in
  web)
    echo "Dashboard: http://localhost:3000   (stop with Ctrl+C)"
    exec pnpm --dir web/dashboard exec next dev -p 3000
    ;;
  api)
    mode="${2:-ready}"
    case "$mode" in ready | slow | stalled | not-ready) ;; *)
      echo "Unknown mode '$mode'. Use: ready, slow, stalled or not-ready." >&2; exit 2 ;;
    esac
    echo "ingest-api: http://localhost:8000, readiness mode '$mode'   (stop with Ctrl+C)"
    exec uv run --package ingest-api --with uvicorn python -c '
import asyncio, sys, uvicorn
from ingest_api.app import create_app

async def ready() -> bool: return True
async def slow() -> bool: await asyncio.sleep(0.6); return True
async def stalled() -> bool: await asyncio.sleep(5); return True
async def not_ready() -> bool: return False

checks = {"ready": ready, "slow": slow, "stalled": stalled, "not-ready": not_ready}
uvicorn.run(create_app([checks[sys.argv[1]]]), port=8000, log_level="warning")' "$mode"
    ;;
  *)
    sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'
    exit 2
    ;;
esac
