# Answer sheet: Day 003, C-fix (how changes land, in the root README)

> Verified? The checks were run against the current files: before the fix, `grep -c "### How changes land" README.md` prints `0` and `grep -c "applied with" challenges/day-002/README.md` prints `1`.

## The answer
In the root `README.md`, under `## Security`:
```markdown
### How changes land
Changes land on `main` only through pull requests merged with **Rebase and merge**. This keeps every red → green commit in the history, so code review and `git bisect` can see each step. The rules live in `.github/rulesets/protect-main.json` and are applied with `gh api --method PUT`, and `scripts/check-repo-baseline.sh` checks them.
```
Delete the same paragraph from `challenges/day-002/README.md`.

Stretch, one more line in `scripts/check-repo-baseline.sh`, next to the other merge checks:
```bash
check "the ruleset file in git allows only rebase merges" \
  "$(jq -r '[.rules[] | select(.type == "pull_request") | .parameters.allowed_merge_methods] == [["rebase"]]' .github/rulesets/protect-main.json)"
```

## Why this way
- The root README is what a new contributor (or a reviewer at a job interview) reads first. Policy hidden in a day's challenge file is invisible.
- The stretch makes your own spec scenario testable: the file in git and the live ruleset are checked by the same filter, so **drift** between them shows up as a failing check.

## Check yourself
1. If someone changes the ruleset in the GitHub UI, which check fails: the live one or the file one?
