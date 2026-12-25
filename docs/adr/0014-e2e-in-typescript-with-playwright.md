# ADR-0014: End-to-end tests in TypeScript with Playwright

- **Status:** accepted; supersedes the pytest-bdd part of ADR-0008
- **Date:** 2026-12-02

## Context and problem
ADR-0008 runs BDD e2e tests with two runners: playwright-bdd for the web, and pytest-bdd for API and event flows. The learner wants all e2e tests in Node.js and TypeScript with Playwright. That is also the most asked-for e2e stack in current QA/SDET postings.

E2E tests are black-box: they reach the system only through its public surfaces (the web, HTTP and Kafka), so their language doesn't need to match the services'.

## Considered options
1. **Keep two runners (ADR-0008).** Each language tests itself, but there are two step vocabularies, two reports and two sets of fixtures to maintain.
2. **One TypeScript project with Playwright and playwright-bdd for every e2e test.** Playwright's `request` fixture (`APIRequestContext`) tests HTTP APIs without a browser; `expect.poll` and `expect(...).toPass()` retry until a condition holds or a timeout expires, which is exactly the eventual-consistency check; a small Kafka helper (the same client as ADR-0013) produces and reads events.
3. **Cucumber.js.** A separate runner, losing Playwright's fixtures, parallelism, traces and reports.

## Decision outcome
**Option 2.** `tests/e2e/` is a pnpm package with Playwright and playwright-bdd:
- `features/`: Gherkin, one feature per journey, scenario names identical to the OpenSpec scenarios. Declarative domain-language steps, as before.
- `steps/`: step definitions in TypeScript, grouped by domain (cameras, incidents, dashboard, builds), not by page.
- `support/`: fixtures for API clients, the Kafka helper, the camera simulator and test data, all through Playwright fixtures.
- Async outcomes use `expect.poll` or `toPass` with an SLO timeout and a clear failure message showing the last observed state. Never fixed sleeps.
- Tags as in ADR-0008: `@smoke` on every PR and after deploys, `@regression` on main and nightly. Every fixed bug first adds a `@regression` scenario.
- Reports: Playwright's JUnit and HTML reporters, CTRF and Allure (ADR-0009).

pytest and Vitest stay for unit, contract and integration tests inside each service.

## Consequences
- One step vocabulary, one report and one place for QA work, written in TypeScript.
- The first e2e suite can start now against `ingest-api` (probes and `POST /events`) through the `request` fixture, before any UI or Kafka exists.
- Python-only learners would need TypeScript to write e2e tests; here that is the point.
- The `bdd-acceptance-testing` skill still mentions pytest-bdd as an option; this ADR decides which one this repo uses.

## Update 2026-12-22 (day 010): the first suite
- `tests/e2e` pins `@playwright/test` 1.66.1 and `playwright-bdd` 10.0.0 (exact versions, both past the 3-day cooldown), checked with a real run: `bddgen` reports missing steps as the red, a web-first `toHaveText` waits through the "Unknown" placeholder.
- The run starts its own dashboard with Playwright's `webServer` on port 3100, with `INGEST_API_URL` pointing where nothing listens (`support/stack.ts`). It uses `next dev` for now: fast, and it works without network access (a production build fetches Google Fonts). Next.js recommends the production build; the CircleCI pipeline will run that.
- Next.js 16 allows one `next dev` per folder, so a run fails while `stack.sh web` is running; the guide and `tests/e2e/README.md` say so.
