#!/usr/bin/env bash
# Day 008 setup (≈5 s each): adds the failing tests, or the TODO, for one step.
#   bash challenges/day-008/setup.sh drill-a   # services/ingest-api/tests/test_rejections.py
#   bash challenges/day-008/setup.sh a         # a TODO at the end of tests/test_events_api.py
# Run from anywhere in the repo. Running a step twice is safe: it skips what's there.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

case "${1:-}" in
  drill-a)
    f=services/ingest-api/tests/test_rejections.py
    if [ -f "$f" ]; then echo "skip  $f (already there)"; else cp "challenges/day-008/starter/$f" "$f"; echo "added $f"; fi
    echo; echo "Next: lab test a rejections   (expected: an error while collecting: No module named 'ingest_api.rejections')"
    echo "      Then save the red step: lab save \"failing tests: which fields the rejection log names\"" ;;
  a)
    f=services/ingest-api/tests/test_events_api.py
    if grep -q "Day 008 · Challenge A" "$f"; then echo "skip  $f (the TODO is already there)"; else
      cat >>"$f" <<'TODO'


# --- Day 008 · Challenge A: the rejection log names only unknown fields ---
# Scenarios: openspec/changes/log-only-unknown-fields/specs/event-ingest/spec.md
# TODO (challenge A, step 2): test_an_invalid_value_writes_no_rejection_log
# Send VALID_DETECTION with a confidence of 1.5, then assert that rejection_logs(caplog)
# finds nothing. Copy the shape of test_an_identity_attribute_is_logged_without_its_value.
TODO
      echo "added the Day 008 TODO at the end of $f"; fi
    echo; echo "Next: write the test at the TODO, then: lab test a invalid_value   (expected: 1 failed)"
    echo "      Then save the red step: lab save \"failing test: an invalid value writes no rejection log\"" ;;
  *)
    echo "usage: bash challenges/day-008/setup.sh drill-a|a" >&2; exit 2 ;;
esac
