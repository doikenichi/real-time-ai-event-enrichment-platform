#!/usr/bin/env bash
# Day 007 setup (≈5 s each): adds the failing tests for one step.
#   bash challenges/day-007/setup.sh a-fix     # services/ingest-api/tests/test_contract.py
#   bash challenges/day-007/setup.sh drill-b   # web/dashboard/lib/service-address.test.ts
#   bash challenges/day-007/setup.sh b         # web/dashboard/components/live-service-status.test.tsx
# Run from anywhere in the repo. Running a step twice is safe: it skips what's there.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

add_file() { # add_file PATH NEXT
  if [ -f "$1" ]; then
    echo "skip  $1 (already there)"
  else
    cp "challenges/day-007/starter/$1" "$1"
    echo "added $1"
  fi
  echo; echo "Next: $2"
}

case "${1:-}" in
  a-fix)
    add_file services/ingest-api/tests/test_contract.py \
      "lab test a contract   (expected: 2 failed, one for 202 and one for 422)
      Then save the red step:
      lab save \"failing contract tests: the schema of each POST /events answer\"" ;;
  drill-b)
    add_file web/dashboard/lib/service-address.test.ts \
      "lab test b service-address   (expected: the file fails to load: ./service-address doesn't exist)
      Then save the red step:
      lab save \"failing tests: ingest-api's address\"" ;;
  b)
    add_file web/dashboard/components/live-service-status.test.tsx \
      "write your scenario's test at the TODO, then: lab test b live-service-status
      (expected: the file fails to load: ./live-service-status doesn't exist)
      Then save the red step:
      lab save \"failing tests: the home page shows ingest-api's real state\"" ;;
  *)
    echo "usage: bash challenges/day-007/setup.sh a-fix|drill-b|b" >&2; exit 2 ;;
esac
