#!/usr/bin/env bash
# Day 003 setup for A (≈10 s): copies the POST /events starter tests into place. Nothing to install.
# Run it AFTER drill A (guide-a, step 2), so the drill's test runs stay clean.
# Run from anywhere in the repo:  bash challenges/day-003/setup.sh
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
starter="challenges/day-003/starter"

copy() { # copy a starter file, but never overwrite your own work
  if [ -e "$2" ]; then echo "skip  $2 (already there)"; else mkdir -p "$(dirname "$2")"; cp "$1" "$2"; echo "added $2"; fi
}

copy "$starter/services/ingest-api/tests/test_events_api.py" services/ingest-api/tests/test_events_api.py

echo
echo "Next: lab test a events_api   (expected: 4 failed; the first one with 'assert 404 == 202')"
