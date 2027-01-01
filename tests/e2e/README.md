# e2e: Watchful's end-to-end scenarios

BDD scenarios that drive the real dashboard in a real browser (ADR-0014).

- `features/`: Gherkin. One feature per journey. Scenario names = the OpenSpec scenario names.
- `steps/`: step definitions in TypeScript, grouped by domain (`dashboard.steps.ts`).
- `support/stack.ts`: the addresses the run uses, shared by the config and the steps.

## Run

```bash
lab test e2e            # every scenario
lab test e2e @smoke     # only the smoke suite (runs on every PR)
lab check e2e           # type-check the steps
```

The run starts its own dashboard on port 3100, with `INGEST_API_URL` pointing where nothing
listens. Stop `stack.sh web` first: Next.js allows one dev server per folder.

After a run: `pnpm --dir tests/e2e exec playwright show-report` opens the HTML report.
`test-results/junit.xml` is the JUnit file CI will read.

## First run on a new machine

The dev container installs Chromium (`.devcontainer/playwright-browsers.sh`). If Playwright
says a browser is missing, run that script once.
