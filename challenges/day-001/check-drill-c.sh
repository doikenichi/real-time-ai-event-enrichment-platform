#!/usr/bin/env bash
# Day 001 · drill C check: is .github/rulesets/protect-main.json a ruleset for the default branch
# with the four rules the baseline needs? Run: bash challenges/day-001/check-drill-c.sh
set -uo pipefail
file=".github/rulesets/protect-main.json"
cd "$(git rev-parse --show-toplevel)"
[ -f "$file" ] || { echo "FAIL $file doesn't exist yet"; exit 1; }
jq empty "$file" 2>/dev/null || { echo "FAIL $file isn't valid JSON"; exit 1; }
failures=0
expect() { if [ "$(jq -r "$2" "$file")" = "true" ]; then echo "PASS $1"; else echo "FAIL $1"; failures=$((failures + 1)); fi; }
# The pull_request rule's parameters, as a list (empty if the rule is missing)
pr='[.rules[]? | select(.type == "pull_request") | .parameters // {}]'
expect "it has a name" '(.name | type) == "string" and (.name | length) > 0'
expect "it's a branch ruleset" '.target == "branch"'
expect "it's active" '.enforcement == "active"'
expect "it targets the default branch" '(.conditions.ref_name.include // []) | index("~DEFAULT_BRANCH") != null'
for rule in pull_request non_fast_forward deletion required_linear_history; do
  expect "it has the $rule rule" "[.rules[]?.type] | index(\"$rule\") != null"
done
expect "pull requests need 0 approvals (solo repo)" '[.rules[]? | select(.type == "pull_request") | .parameters.required_approving_review_count] == [0]'
expect "conversations must be resolved" "$pr | map(.required_review_thread_resolution) == [true]"
for param in dismiss_stale_reviews_on_push require_code_owner_review require_last_push_approval \
  required_approving_review_count required_review_thread_resolution; do
  expect "pull_request has the required parameter $param" "$pr | length == 1 and (.[0] | has(\"$param\"))"
done
# A misspelled key (even a stray space) is a different key
expect "pull_request has no unknown parameter names" "$pr | length == 1 and (.[0] | keys - [
  \"allowed_merge_methods\", \"dismiss_stale_reviews_on_push\", \"dismissal_restriction\",
  \"require_code_owner_review\", \"require_extra_approval_for_unattributed_changes\",
  \"require_last_push_approval\", \"required_approving_review_count\",
  \"required_review_thread_resolution\", \"required_reviewers\"] == [])"
expect "required_reviewers is left out, or each entry is complete" \
  "$pr | all(.[].required_reviewers[]?; has(\"file_patterns\") and has(\"minimum_approvals\") and has(\"reviewer\"))"
expect "only the pull_request rule has parameters" 'all(.rules[]?; .type == "pull_request" or (has("parameters") | not))'
[ "$failures" -eq 0 ] && echo "All drill checks passed." || { echo "$failures check(s) failed."; exit 1; }
