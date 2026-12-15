#!/usr/bin/env bash
# Day 006 setup (≈10 s each): adds the first failing tests for one step. Nothing to install.
#   bash challenges/day-006/setup.sh drill-a   # new file tests/test_event_accepted.py
#   bash challenges/day-006/setup.sh a         # appends to tests/test_events_api.py (after drill A)
#   bash challenges/day-006/setup.sh c         # appends to tests/test_events.py
# Run from anywhere in the repo. Running a step twice is safe: it skips what's there.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
starter="challenges/day-006/starter/services/ingest-api/tests"
tests="services/ingest-api/tests"

add_block() { # add_block TARGET STARTER MARKER NEXT
  if grep -q "$3" "$1"; then
    echo "skip  $1 (already has $3)"
  else
    cat "$2" >> "$1"
    echo "added $3 to $1"
  fi
  echo; echo "Next: $4"
}

case "${1:-}" in
  drill-a)
    if [ -f "$tests/test_event_accepted.py" ]; then
      echo "skip  $tests/test_event_accepted.py (already there)"
    else
      cp "$starter/test_event_accepted.py" "$tests/test_event_accepted.py"
      echo "added $tests/test_event_accepted.py"
    fi
    echo; echo "Next: lab test a accepted_answer   (expected: an ImportError naming EventAccepted)" ;;
  a)
    add_block "$tests/test_events_api.py" "$starter/accepted_answer_tests.py.txt" \
      "def test_the_accepted_answer_names_the_detections_event_id" \
      "lab test a event_id   (expected: 1 failed, assert {'event_id ': '123'} == {'event_id': '6f1c…'})
      Write your own test at the TODO, see 2 failed, then save the red step:
      lab save \"failing tests: the accepted answer names the detection's event id\"" ;;
  c)
    add_block "$tests/test_events.py" "$starter/camera_id_tests.py.txt" \
      "def test_a_camera_id_of_1_to_64_characters_is_accepted" \
      "lab test a camera_id   (expected: 2 passed: there is no limit yet, so the accepted side is already green)
      Write the refused side at the TODO, see 2 failed, then save the red step:
      lab save \"failing regression test: a camera id outside 1 to 64 characters is refused\"" ;;
  *)
    echo "usage: bash challenges/day-006/setup.sh drill-a|a|c" >&2; exit 2 ;;
esac
