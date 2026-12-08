#!/usr/bin/env bash
# Day 005 setup for B (≈10 s): copies the challenge's first failing tests into
# web/dashboard/lib/fetch-service-state.test.ts. Nothing to install.
# Run it AFTER drill B (guide-b, step 4), so the drill's test runs stay clean.
# Run from anywhere in the repo:  bash challenges/day-005/setup.sh
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
target="web/dashboard/lib/fetch-service-state.test.ts"
starter="challenges/day-005/starter/web/dashboard/lib/fetch-service-state.test.ts"

if [ -f "$target" ]; then
  echo "skip  $target (already there)"
else
  cp "$starter" "$target"
  echo "added $target"
fi

echo
echo "Next: lab test b fetch-service-state   (expected: 3 failed; the error names fetchServiceState)"
