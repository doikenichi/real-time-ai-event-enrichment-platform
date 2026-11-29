# Guide for Challenge C: rebase merges only, as code

Level 2 (supported): the steps, a check after each, and hints. Time: about 8 minutes at your pace, after drill C (4 min).

**Fast path:**
1. Drill C: two failing checks in `scripts/check-repo-baseline.sh`.
2. Add the missing scenario to `openspec/changes/require-rebase-merges/`.
3. Add `"allowed_merge_methods": ["rebase"]` to the `pull_request` rule in `.github/rulesets/protect-main.json`, and apply it with `gh api --method PUT …/rulesets/<id>`.
4. `gh api --method PATCH repos/{owner}/{repo} -F allow_squash_merge=false`
5. `scripts/check-repo-baseline.sh`: all green. Add one README paragraph, then `lab save`.

---

## Step 1: Spec (2 min)
Replace the TODO in `openspec/changes/require-rebase-merges/specs/repository-governance/spec.md` with the scenario that proves **the ruleset in git matches the one on GitHub**: what must `.github/rulesets/protect-main.json` say about merge methods?
**Check:** `openspec validate require-rebase-merges --strict` → valid.

## Step 2: Change the file, then apply it (3 min)

**Idea: PUT replaces.** Yesterday you *created* the ruleset with `POST`. To change it, send the whole file again with `PUT` to that ruleset's URL. `PUT` means "make it exactly this", so running it twice gives the same result (it's **idempotent**). That's why the JSON file in git can stay the single source of truth: change the file, apply it, done. Terraform and Argo CD work the same way, on a bigger scale.

1. In `.github/rulesets/protect-main.json`, add `"allowed_merge_methods": ["rebase"]` to the `pull_request` rule's `parameters`.
   **Check:** `bash challenges/day-001/check-drill-c.sh` → still `All drill checks passed.` (the drill check knows this parameter).
2. Find the ruleset's id: `gh api repos/{owner}/{repo}/rulesets --jq '.[] | "\(.id) \(.name)"'`
3. Apply the file: `gh api --method PUT repos/{owner}/{repo}/rulesets/<id> --input .github/rulesets/protect-main.json`

**Check:** `scripts/check-repo-baseline.sh` → `1 check(s) failed.` Only squash is left.

<details><summary>Hint: HTTP 422</summary>GitHub rejected the JSON. Read the message: usually a typo in a key, or a missing comma before the new line.</details>

## Step 3: Turn off squash in the settings (1 min)
The ruleset blocks squash on `main`. The repository setting removes the button from every PR. Use both: if one of them drifts, the other still holds (**defence in depth**).
```bash
gh api --method PATCH repos/{owner}/{repo} -F allow_squash_merge=false --jq '{allow_squash_merge, allow_rebase_merge, allow_merge_commit}'
```
**Expected:** `{"allow_merge_commit":false,"allow_rebase_merge":true,"allow_squash_merge":false}`.
**Check:** `scripts/check-repo-baseline.sh` → `All checks passed.`
**Commit:** `lab save "rebase merges only, as code"`

## Step 4: Docs (2 min)
In `README.md`, under **Security**, add 2–3 sentences: changes land on `main` only through PRs merged with **Rebase and merge**; why (each red → green commit stays in the history, so reviews and `git bisect` can see each step); and that the rules live in `.github/rulesets/protect-main.json` and are applied with `gh api --method PUT`.
**Commit:** `lab save "README: how changes land"`

From now on, merge your PRs (and the mentor's) with **Rebase and merge**. It's the only button left.

## Glossary
- **Idempotent:** doing it twice has the same effect as doing it once.
- **Configuration drift:** live settings slowly differing from what's written down.
- **Defence in depth:** two independent controls, so that one failure isn't a breach.

## Learn more
- [GitHub REST: update a repository ruleset](https://docs.github.com/en/rest/repos/rules#update-a-repository-ruleset) · [available rules (merge methods)](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets)
- [GitHub: about merge methods](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github)
- [MDN: idempotent methods](https://developer.mozilla.org/en-US/docs/Glossary/Idempotent)
