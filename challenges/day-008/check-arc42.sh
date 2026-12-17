#!/usr/bin/env bash
# Day 008 docs check (≈1 s): every test that arc42 §8 names must exist in the code.
# Docs that name tests nobody wrote send the next reader on a hunt for nothing.
#   bash challenges/day-008/check-arc42.sh
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
section="$(sed -n '/^## 8\./,/^## 9\./p' docs/architecture/README.md)"
names="$(grep -o '`test_[a-z0-9_]*`' <<<"$section" | tr -d '`' | sort -u || true)"
[ -n "$names" ] || { echo "FAIL  arc42 §8 names no tests"; exit 1; }
failed=0
for name in $names; do
  if grep -rqs "def $name(" services/*/tests; then echo "ok    $name"; else echo "FAIL  $name: no test has this name"; failed=1; fi
done
exit "$failed"
