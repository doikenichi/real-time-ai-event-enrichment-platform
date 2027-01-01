## Why
The home page's status has unit tests, but nothing checks the real page in a real browser. On Day 009 the only check was by hand (the exploratory session). A scenario that runs on every PR catches a broken page before Maya sees it (journey J1, feature F2).

## What Changes
- A new e2e suite in `tests/e2e` (Playwright and playwright-bdd, ADR-0014). The mentor commits the setup.
- Its first scenario is the dashboard spec's "the home page shows ingest-api as unavailable when it can't be reached", with the same name, in the smoke suite.

## Impact
- Affected specs: `acceptance-tests` (new)
- Affected code: `tests/e2e/features/home.feature` (new), `tests/e2e/steps/dashboard.steps.ts`
- Not included: the "healthy" scenario (it needs ingest-api started by the suite, next part), running the suite in CircleCI (the first pipeline), and Day 009's issue #34 (see the Day 009 review: the page behaves as the spec says)
