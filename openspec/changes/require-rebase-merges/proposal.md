# Allow only rebase merges

## Why
The baseline keeps a linear history *and* each TDD commit. Squash merging was still allowed, and PR #13 was squash-merged: 31 commits became one on `main`, and the red → green steps were lost from the history. Rebase merging is the only method that keeps both.

## What changes
- Repository setting: squash merging is disabled (merge commits already are)
- The `pull_request` rule of the `main` ruleset allows only `rebase` (`allowed_merge_methods`), so the setting can't drift back
- `.github/rulesets/protect-main.json` stays the source of truth, applied with `gh api --method PUT`
- `scripts/check-repo-baseline.sh` checks both

## Impact
- Capability: `repository-governance`
- Settings: merge options, the `main` ruleset
- Docs: `README.md` (how changes land)
