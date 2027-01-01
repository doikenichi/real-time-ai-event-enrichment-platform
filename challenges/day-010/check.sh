#!/usr/bin/env bash
# Day 010 checks. Run from anywhere in the repo:
#   bash challenges/day-010/check.sh drill   # the feature file
#   bash challenges/day-010/check.sh c       # the steps run green, and the spec has no TODO
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
fails=0
ok() { echo "ok   $1"; }
no() { echo "FAIL $1"; fails=$((fails + 1)); }

feature=tests/e2e/features/home.feature
name="the home page shows ingest-api as unavailable when it can't be reached"

check_drill() {
  [ -f "$feature" ] && ok "$feature exists" || { no "$feature is missing"; return; }
  grep -q "Scenario: $name\$" "$feature" && ok "the scenario has the spec's name" \
    || no "no line 'Scenario: $name' (copy the name from openspec/specs/dashboard-status/spec.md)"
  grep -q "@smoke" "$feature" && ok "tagged @smoke" || no "no @smoke tag"
  grep -qE "^\s*Then the heading \"Watchful\" is already there" "$feature" \
    && grep -qE "^\s*(And|Then) the status labelled \"ingest-api\" shows \"Unavailable\"" "$feature" \
    && ok "the Then lines quote the values" || no "the Then lines don't match the guide's step 2"
}

check_c() {
  check_drill
  grep -q "TODO" openspec/changes/add-home-smoke-scenario/specs/acceptance-tests/spec.md \
    && no "the spec delta still has a TODO" || ok "spec delta: no TODO"
  npx -y @fission-ai/openspec@latest validate add-home-smoke-scenario --strict >/dev/null 2>&1 \
    && ok "openspec validate --strict" || no "openspec validate --strict"
  if bash scripts/lab test e2e @smoke >/tmp/day-010-e2e.log 2>&1; then
    ok "lab test e2e @smoke passes"
  else
    no "lab test e2e @smoke fails (see /tmp/day-010-e2e.log)"
  fi
}

case "${1:-}" in
  drill) check_drill ;;
  c) check_c ;;
  *) sed -n '2,4p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
[ "$fails" -eq 0 ]
