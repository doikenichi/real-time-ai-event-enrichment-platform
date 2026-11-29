# Tasks

## 1. Spec
- [ ] 1.1 Add the "ruleset in git matches GitHub" scenario; `openspec validate require-rebase-merges --strict` passes

## 2. Tests (red)
- [ ] 2.1 Drill C: two new checks in `scripts/check-repo-baseline.sh` fail

## 3. Configuration (green)
- [ ] 3.1 `allowed_merge_methods: ["rebase"]` in `.github/rulesets/protect-main.json`, applied with `gh api --method PUT`
- [ ] 3.2 Squash merging disabled with `gh api --method PATCH`
- [ ] 3.3 `scripts/check-repo-baseline.sh`: all checks pass

## 4. Docs
- [ ] 4.1 `README.md`: how changes land (rebase merge only, and why)
