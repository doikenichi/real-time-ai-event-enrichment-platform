# Guide C — Make the scenario run (≈15 min)

**Fast path**
1. `lab start 010` (do drill C first)
2. In `tests/e2e/steps/dashboard.steps.ts`, add two `Then` steps (step 2)
3. `lab test e2e` → `1 passed`
4. Expect "Healthy" for a moment → red → put it back
5. `lab save "e2e: the home page scenario runs (green)"`

## Step 1 — Read what's there (3 min)

Open `tests/e2e/steps/dashboard.steps.ts`. It has the `Given` and the `When`.
Each step is a sentence plus a function. When Playwright reads a line of your feature, it runs the function whose sentence matches.

Example on another problem (the coffee machine):

```ts
Then("the screen shows {string}", async ({ page }, text: string) => {
  await expect(page.getByRole("alert")).toHaveText(text);
});
```

- `{string}` matches a value in double quotes, and passes it in as `text`.
- `{ page }` is the browser tab Playwright gives you.

## Step 2 — Write the two Then steps (6 min)

Below the comment line, add:
1. `the heading {string} is already there`: find the heading by its role and name, and expect it to be visible.
2. `the status labelled {string} shows {string}`: find the element with role `status` and that name, and expect its text.

**Check:** `lab test e2e` → `1 passed`. The first run takes about 20 s (it starts the dashboard).

<details><summary>Hint 1: which roles?</summary>The page has an <code>&lt;h1&gt;</code> (role <code>heading</code>) and an <code>&lt;output aria-label="ingest-api"&gt;</code> (role <code>status</code>). Same <code>getByRole</code> as your Vitest tests on Day 002.</details>
<details><summary>Hint 2: which expect?</summary><code>toBeVisible()</code> for the heading. <code>toHaveText(…)</code> for the status. Both need <code>await</code>.</details>
<details><summary>Hint 3: "Another next dev server is already running"</summary>Stop <code>stack.sh web</code> (Ctrl+C), then run again.</details>

## Step 3 — Break it on purpose (3 min)

In `home.feature`, change `"Unavailable"` to `"Healthy"`. Run `lab test e2e`.
You should see `Expected: "Healthy"` and `Received: "Unavailable"`. That proves the test can fail. Put `"Unavailable"` back.

Notice: the page first shows "Unknown", then "Unavailable". `toHaveText` keeps checking until the text matches (5 s at most). No sleep needed.

## Step 4 — The spec's tag, then commit (3 min)

1. In `openspec/changes/add-home-smoke-scenario/specs/acceptance-tests/spec.md`, replace the `TODO(you)` with the tag that runs on every PR.
2. **Check:** `bash challenges/day-010/check.sh c` → all `ok`.
3. `lab save "e2e: the home page scenario runs (green)"`, then `lab finish`, then `lab feedback`.

Stuck for 10 minutes? `lab answer c`.
