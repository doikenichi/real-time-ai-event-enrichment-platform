#!/usr/bin/env bash
# Day 002 setup for B (≈10 s): copies the dashboard starter tests into place. Nothing to install today.
# (A's starter test is copied in guide-a, step 2, after drill A, so that drill A's runs stay clean.)
# Run from anywhere in the repo:  bash challenges/day-002/setup.sh
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
starter="challenges/day-002/starter"

copy() { # copy a starter file, but never overwrite your own work
  if [ -e "$2" ]; then echo "skip  $2 (already there)"; else mkdir -p "$(dirname "$2")"; cp "$1" "$2"; echo "added $2"; fi
}

copy "$starter/web/dashboard/lib/services.test.ts" web/dashboard/lib/services.test.ts
copy "$starter/web/dashboard/__tests__/page.test.tsx" web/dashboard/__tests__/page.test.tsx

echo
echo "Next: drill B (challenges/day-002/drill-b.md). Expected red run:"
echo "  lab test b services -> Failed to resolve import \"./services\" (or: Cannot find module)"
