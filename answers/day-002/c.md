# Answer sheet: Day 002, Challenge C (rebase merges only)

> Verified: the edited JSON passes `check-drill-c.sh`, and the drill's checks were run live. The `PUT` and `PATCH` weren't run by the mentor, because changing your settings is yours to do.

## The answer
In `.github/rulesets/protect-main.json`, the `pull_request` rule's parameters gain one line:
```json
"required_review_thread_resolution": true,
"allowed_merge_methods": ["rebase"]
```
Then:
```bash
gh api repos/{owner}/{repo}/rulesets --jq '.[] | "\(.id) \(.name)"'        # 28356351 main protection ruleset
gh api --method PUT repos/{owner}/{repo}/rulesets/28356351 --input .github/rulesets/protect-main.json
gh api --method PATCH repos/{owner}/{repo} -F allow_squash_merge=false
scripts/check-repo-baseline.sh                                              # All checks passed.
```
The spec scenario: *GIVEN `.github/rulesets/protect-main.json` on the default branch, WHEN its `pull_request` rule is read, THEN its allowed merge methods are exactly `rebase`, the same as the active rule on GitHub.*

The README paragraph, for example: "Changes reach `main` only through pull requests merged with **Rebase and merge**. Rebasing keeps every red → green commit in the history, so reviews, the pace report and `git bisect` can see each step. The rules are in `.github/rulesets/protect-main.json`, applied with `gh api --method PUT`."

## Why this way
| Choice | Alternative | Trade-off |
|---|---|---|
| rebase only | squash only (common at many companies) | squash gives one tidy commit per PR, but it loses the TDD steps this lab is graded on. Rebase keeps them, at the cost of needing clean commit messages. |
| `PUT` the whole file | `PATCH` one field, or the web UI | `PUT` makes the file the single source of truth (declarative, idempotent). The UI drifts from git without anyone noticing. |
| repo setting **and** ruleset | either one | defence in depth: the ruleset still blocks squash on `main` if someone re-enables it in the settings. |

## Common mistakes
- `POST` again: it creates a **second** ruleset, which the check would still pass, so check the list afterwards.
- `-f allow_squash_merge=false`: `-f` sends the *string* `"false"`, and `-F` sends a boolean.
- Forgetting the comma before the new JSON line: HTTP 422 (Unprocessable Entity), "Invalid request".

## Check yourself
1. Why is `PUT` idempotent, but `POST` isn't?
2. What would `git bisect` lose if PRs were squash-merged?
3. How would you detect configuration drift between the file and GitHub automatically? (A CI job that runs this check nightly.)
