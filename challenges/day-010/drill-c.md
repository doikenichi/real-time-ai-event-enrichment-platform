# Drill C — Write the scenario (≈8 min)

**What you make:** `tests/e2e/features/home.feature`, one scenario in plain words.
**Why:** the challenge makes this file run. Today it is the red test.
**New idea:** a Gherkin feature file.

## The idea in 4 lines

A feature file is a test written as sentences. `Given` sets the scene, `When` is the action, `Then` is what you check.
A tag like `@smoke` puts the scenario in a group, so you can run just that group.
Example on another problem (a coffee machine, not our product):

```gherkin
@smoke
Feature: Coffee machine
  Scenario: an empty tank shows a warning
    Given the water tank is empty
    When I press "Espresso"
    Then the screen shows "Fill the tank"
```

## Steps

1. **Find the name (1 min).** Open `openspec/specs/dashboard-status/spec.md`. Find the scenario *"the home page shows ingest-api as unavailable when it can't be reached"*. Your scenario uses this exact name and its 4 lines.
2. **Write the file (4 min).** Create `tests/e2e/features/home.feature`:
   - line 1: the tag `@smoke`
   - a `Feature:` line: *The home page shows the real state of each service*
   - the `Scenario:` with the spec's name
   - four lines, with values in double quotes:
     `Given ingest-api can't be reached` · `When Maya opens the home page` · `Then the heading "Watchful" is already there` · `And the status labelled "ingest-api" shows "Unavailable"`

   The Given and When lines must match the steps already in `tests/e2e/steps/dashboard.steps.ts` word for word.
3. **Check (1 min):** `bash challenges/day-010/check.sh drill` → 4 × `ok`.
4. **See it red (1 min):** `lab test e2e` → `Missing step definitions: 2`. That's the red: the two `Then` lines have no code yet.
5. **Commit (1 min):** `lab save "e2e: the home page scenario (red)"`

<details><summary>Hint: check.sh says the name doesn't match</summary>Copy the name from the spec, don't type it. The apostrophe in <code>can't</code> must be a plain <code>'</code>.</details>

<details><summary>Hint: lab test e2e says a browser is missing</summary>Run <code>bash .devcontainer/playwright-browsers.sh</code> once (2 min), then try again.</details>

Stuck for 10 minutes? `lab answer drill-c`.
