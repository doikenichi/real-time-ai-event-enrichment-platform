#!/usr/bin/env bash
# Day 009 "done when" (≈1 s). Checks the shape of your work, not its content: the content
# is what the review reads.
#   bash challenges/day-009/check.sh          # both parts
#   bash challenges/day-009/check.sh session  # only the session sheet
#   bash challenges/day-009/check.sh b-fix    # only the B-fix
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
failed=0
ok() { echo "ok    $1"; }
fail() { echo "FAIL  $1"; failed=1; }

check_session() {
  local f=docs/testing/exploratory/sessions/day-009.md
  [ -f "$f" ] || { fail "$f is missing (run: bash challenges/day-009/setup.sh sheet)"; return; }
  if grep -q "TODO" "$f"; then fail "the sheet still has a TODO (charter, commit or browser)"; else ok "no TODO left"; fi
  if grep -q "YYYY-MM-DD" "$f"; then fail "the title still says YYYY-MM-DD"; else ok "the title has a date"; fi
  local notes
  notes=$(sed -n '/^## Notes/,/^## Bugs/p' "$f" | sed '/<!--/,/-->/d' | grep -cE '^- .*[^[:space:]-].*→')
  if [ "$notes" -ge 5 ]; then ok "$notes notes in the form 'did → saw'"; else
    fail "$notes notes with an arrow (→); write at least 5 lines like '- 19:02 did … → saw …'"; fi
  local field line starter=challenges/day-009/starter/docs/testing/exploratory/sessions/day-009.md
  for field in Past Results Obstacles Outlook Feelings "Time split"; do
    line=$(grep -E "^- \*\*$field:\*\*" "$f" | head -1)
    if [ -n "$line" ] && ! grep -qxF -- "$line" "$starter" && [[ "$line" =~ :\*\*\ .*[0-9A-Za-z] ]]; then
      ok "debrief: $field"; else fail "debrief: $field is still the template text"; fi
  done
}

check_bfix() {
  if grep -q "process.env.LOCAL_INGEST_API" web/dashboard/lib/service-address.ts; then
    fail "service-address.ts still reads process.env.LOCAL_INGEST_API"; else
    ok "service-address.ts reads only INGEST_API_URL (through serviceAddress)"; fi
  if grep -q 'show as "Unavailable"' web/dashboard/README.md &&
    grep -q "falls back to" web/dashboard/README.md &&
    sed -n '/falls back to/,/pnpm dev/p' web/dashboard/README.md | grep -q 'so the service will show as "Unavailable"'; then
    fail "web/dashboard/README.md still says the default address shows Unavailable"; else
    ok "web/dashboard/README.md no longer says the default shows Unavailable"; fi
}

case "${1:-all}" in
  session) check_session ;;
  b-fix) check_bfix ;;
  all) check_session; check_bfix ;;
  *) echo "usage: bash challenges/day-009/check.sh [session|b-fix]"; exit 2 ;;
esac
exit "$failed"
