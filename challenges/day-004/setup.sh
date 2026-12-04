#!/usr/bin/env bash
# Day 004 setup for A (≈10 s): appends the first logging test to
# services/ingest-api/tests/test_events_api.py. Nothing to install.
# Run it AFTER drill A (guide-a, step 2), so the drill's test runs stay clean.
# Run from anywhere in the repo:  bash challenges/day-004/setup.sh
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
target="services/ingest-api/tests/test_events_api.py"
starter="challenges/day-004/starter/services/ingest-api/tests/logging_tests.py.txt"

if grep -q "def test_an_identity_attribute_is_logged_without_its_value" "$target"; then
  echo "skip  $target (the logging test is already there)"
else
  cat "$starter" >> "$target"
  echo "added the logging test to $target"
fi

echo
echo "Next: lab test a logged   (expected: 1 failed, with 'assert 0 == 1')"
