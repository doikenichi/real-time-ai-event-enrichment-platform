# Answer sheet: Day 002, drill C (failing checks first)

> Verified: run live against the repository on 2026-11-29. It gave `2 check(s) failed.`, exactly these two, before the settings change.

## The answer
In `scripts/check-repo-baseline.sh`, next to the merge checks:
```bash
check "squash merges are disabled" "$(jq -r '(.allow_squash_merge | not)' <<<"$repo_json")"
rules_json=$(gh api "repos/$REPO/rules/branches/$default_branch")
check "the ruleset allows only rebase merges" \
  "$(jq -r '[.[] | select(.type == "pull_request") | .parameters.allowed_merge_methods] == [["rebase"]]' <<<"$rules_json")"
```

## Line by line
- `.allow_squash_merge | not`: `true` when squash is **off**, which is what PASS should mean.
- `rules/branches/main`: the **effective** rules on the branch, from every ruleset, which is what's really enforced.
- `select(.type == "pull_request")`: keeps only the PR rule. `[...] == [["rebase"]]` also fails when there's no PR rule, or more than one.

## Check yourself
1. Why compare with `[["rebase"]]` and not `["rebase"]`?
2. Why read the branch's effective rules rather than the ruleset file?
