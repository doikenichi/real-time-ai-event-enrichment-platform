#!/usr/bin/env bash
# Challenge B's last check (≈30 s): the real page, built for production, next to the real
# ingest-api. No fakes. Playwright takes this job over in the next C challenge.
#   bash challenges/day-007/check-home.sh
# It builds the dashboard, then opens the home page twice: with ingest-api up, and with it down.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
API_PORT=8017 WEB_PORT=3017
LOGS="$(mktemp -d)"
api="" web=""

stop() { # stop PID: the process and the children it started
  [ -n "$1" ] || return 0
  pkill -TERM -P "$1" 2>/dev/null || true
  kill "$1" 2>/dev/null || true
  wait "$1" 2>/dev/null || true
}
trap 'stop "$web"; stop "$api"' EXIT

wait_for() { # wait_for URL LOG: up to 30 s
  for _ in $(seq 60); do curl -s -o /dev/null "$1" && return 0; sleep 0.5; done
  echo "FAIL  $1 didn't start; see $2"; exit 1
}

# The states the page shows, in the order they arrive: first the placeholder, then the answer.
states() { curl -sN "http://localhost:$WEB_PORT/" | grep -o '<output[^>]*>[^<]*' | sed 's/.*>//' | paste -sd' '; }

expect() { # expect CASE WANTED
  local got; got="$(states)"
  if [ "$got" = "$2" ]; then echo "ok    $1: $got"; else echo "FAIL  $1: expected '$2', got '$got'"; failed=1; fi
}

echo "Building the dashboard..."
if ! pnpm --dir web/dashboard exec next build >"$LOGS/build.log" 2>&1; then
  echo "FAIL  the build stopped:"; grep -m1 -A4 "Error" "$LOGS/build.log" || tail -20 "$LOGS/build.log"; exit 1
fi

(cd web/dashboard && INGEST_API_URL="http://localhost:$API_PORT" exec node node_modules/next/dist/bin/next start -p "$WEB_PORT") >"$LOGS/web.log" 2>&1 &
web=$!
bash challenges/day-007/run-ingest-api.sh "$API_PORT" >"$LOGS/api.log" 2>&1 &
api=$!
wait_for "http://localhost:$API_PORT/livez" "$LOGS/api.log"
wait_for "http://localhost:$WEB_PORT/" "$LOGS/web.log"

failed=0
expect "ingest-api is up  " "Unknown Healthy"
stop "$api"; api=""
expect "ingest-api is down" "Unknown Unavailable"
exit "$failed"
