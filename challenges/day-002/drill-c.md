# Practice drill C: write the failing checks first (≈4 min at your pace)

The warm-up for Challenge C is a real piece of the repo: two new checks in `scripts/check-repo-baseline.sh`, the test for the baseline. You write them **before** changing any setting, so you see them go red. It's the same TDD loop, with a shell script as the test.

**Concepts:** rulesets (review), and reading JSON from an API with `jq`, which is new and small.
**Answer sheet:** `lab answer drill-c`, after you've tried.

## 1. Read how a check is written (1 min)
Open `scripts/check-repo-baseline.sh` and find this line:
```bash
check "merge commits are disabled" "$(jq -r '(.allow_merge_commit | not)' <<<"$repo_json")"
```
- `check "<name>" "<true or false>"` prints PASS or FAIL.
- `jq -r '<filter>'` reads a value from the repository's JSON (`repo_json`, from `GET /repos/{owner}/{repo}`), and `| not` flips it.

To look at the raw JSON yourself, run `gh api repos/{owner}/{repo} --jq '{allow_squash_merge, allow_rebase_merge}'`. `gh` fills in `{owner}` and `{repo}` for you.

## 2. Your turn: two checks (3 min)
Add, next to the other merge checks:
1. **"squash merges are disabled"**: the same shape as the merge-commit check, on the field `allow_squash_merge`.
2. **"the ruleset allows only rebase merges"**: from the active rules on the default branch (the script already fetches them for the ruleset checks), the `pull_request` rule's `parameters.allowed_merge_methods` must be exactly `["rebase"]`.

**Check:** `scripts/check-repo-baseline.sh`. **Expected:** `2 check(s) failed.`, and they're exactly your two. **Commit:** `lab save "failing checks: rebase merges only"`

<details><summary>Hint 1: getting the rules as JSON</summary>The script stores only the rule <em>types</em> in <code>rules</code>. Fetch the full list once more: <code>rules_json=$(gh api "repos/$REPO/rules/branches/$default_branch")</code>.</details>
<details><summary>Hint 2: the jq filter</summary>Select the rule by type, then compare its list: <code>[.[] | select(.type == "pull_request") | .parameters.allowed_merge_methods] == [["rebase"]]</code>. It gives <code>true</code> or <code>false</code>, which is what <code>check</code> needs.</details>

## How Challenge C uses it
Challenge C changes the settings until these two checks are green, without touching the script again.
