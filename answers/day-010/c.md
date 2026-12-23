# Answer sheet: Day 010, C (the two Then steps)

> Verified? **Yes**, on 2026-12-22: with these steps and the drill's feature file, the scenario ran green in Chromium (`1 passed`, 2.0 s, dashboard on `next dev`). Changing the expected text to "Healthy" made it red with `Expected: "Healthy"` / `Received: "Unavailable"`. Run with Node.js 22 and the sandbox's preinstalled Chromium, so the browser version differed from Playwright 1.66's own.

## The answer
At the end of `tests/e2e/steps/dashboard.steps.ts`:
```ts
Then("the heading {string} is already there", async ({ page }, name: string) => {
  await expect(page.getByRole("heading", { name })).toBeVisible();
});

Then(
  "the status labelled {string} shows {string}",
  async ({ page }, name: string, text: string) => {
    await expect(page.getByRole("status", { name })).toHaveText(text);
  },
);
```
In `openspec/changes/add-home-smoke-scenario/specs/acceptance-tests/spec.md`, the TODO becomes `` `@smoke` ``.

## Line by line
- `Then("…{string}…", fn)`: the sentence must match the feature line. Each `{string}` passes the quoted value to `fn`, in order, after the fixtures.
- `{ page }`: a Playwright **fixture**, a fresh browser tab for this scenario.
- `getByRole("heading", { name })`: finds the `<h1>` by what a screen reader announces. `{ name }` is short for `{ name: name }`.
- `toBeVisible()`: waits until the heading is on screen.
- `getByRole("status", { name })`: your `<output aria-label="ingest-api">` has the role `status`. Same query as your Vitest tests.
- `toHaveText(text)`: a **web-first assertion**. It keeps checking until the text matches, up to 5 s. The page shows "Unknown" first, then "Unavailable": the assertion simply waits.
- `await`: without it, the step ends before the check runs, and the test passes whatever the page says.

## Why this way
- **User-facing locators** (roles and names) survive redesigns. A CSS class or a test id would break when the markup changes, and wouldn't check accessibility.
- **No sleeps:** `waitForTimeout(2000)` is slow when the page is fast, and flaky when it's slow. Retrying assertions are both fast and stable.
- **Alternative:** `toContainText` (a part of the text). `toHaveText` is stricter: "Unavailable!" or "Unavailable (old)" would fail it, which is what we want.

## Common mistakes
- Forgetting `await` before `expect(...)`: green even when wrong. The "break it on purpose" step catches this.
- `getByText("Unavailable")`: it finds the word anywhere on the page, not in *the ingest-api status*.
- `expect(await locator.textContent()).toBe(text)`: reads once, without retrying. It may read "Unknown" and fail at random (a flaky test).
- Running while `stack.sh web` runs: "Another next dev server is already running".

## Check yourself
1. Why does `toHaveText` pass even though the page first says "Unknown"?
2. What happens if you remove `await` and expect "Healthy"?
3. Where does the dashboard get the address where nothing listens? (Hint: `support/stack.ts`, then `playwright.config.ts`.)
