#!/usr/bin/env bash
# Day 009 setup (≈5 s): adds the session sheet you fill in during the session.
#   bash challenges/day-009/setup.sh sheet   # docs/testing/exploratory/sessions/day-009.md
# Run from anywhere in the repo. Running it twice is safe: it skips what's there.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"

case "${1:-}" in
  sheet)
    f=docs/testing/exploratory/sessions/day-009.md
    if [ -f "$f" ]; then echo "skip  $f (already there)"; else
      cp "challenges/day-009/starter/$f" "$f"; echo "added $f"; fi
    echo; echo "Next: open $f and finish the charter's last line (guide-c, step 1)." ;;
  *)
    sed -n '2,4p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
