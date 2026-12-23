# Answer sheet: Day 010, drill C (the home page scenario, in Gherkin)

> Verified? **Yes**, on 2026-12-22: with this file, `bash challenges/day-010/check.sh drill` → 4 × ok, and `bddgen` → `Missing step definitions: 2` (the red). Run with Node.js 22 in the sandbox (Node.js 26 isn't installed there).

## The answer
`tests/e2e/features/home.feature`:
```gherkin
@smoke
Feature: The home page shows the real state of each service
  Maya opens the dashboard to check that everything is running (journey J1).

  Scenario: the home page shows ingest-api as unavailable when it can't be reached
    Given ingest-api can't be reached
    When Maya opens the home page
    Then the heading "Watchful" is already there
    And the status labelled "ingest-api" shows "Unavailable"
```

## Line by line
- `@smoke`: a tag. On the `Feature`, every scenario inside gets it. `--grep @smoke` runs only these.
- `Feature:` names the behaviour. The free text under it is a description; it isn't run.
- `Scenario:` uses the spec's exact name, so a failing test points straight at the requirement it breaks.
- `Given` / `When`: these sentences already exist in `steps/dashboard.steps.ts`, word for word.
- `Then` / `And`: `And` continues the step before it (here a `Then`). The values in double quotes become parameters (`{string}`), so one step can check any heading or any status.

## Why this way
- **Declarative steps:** "Maya opens the home page", not "click the address bar, type localhost:3100". The scenario says *what*, the steps say *how*. If the page changes, only the steps change.
- **The same name as the spec:** the feature file is living documentation. Anyone can read it next to the spec.
- **Alternative:** tag only the scenario, not the feature. Also fine; tag the feature when every scenario in it belongs to the group.

## Common mistakes
- A typed apostrophe (`’` instead of `'`) in `can't`: the name and the Given step no longer match. Copy, don't type.
- A sentence that differs by one word from the step (`Maya opens the homepage`): bddgen lists it as a missing step.
- Values without quotes: `{string}` only matches text in double quotes.

## Check yourself
1. Why does the scenario name match the spec exactly?
2. What would `lab test e2e @regression` run today?
3. Why is "Maya opens the home page" better than "go to http://localhost:3100/"?
