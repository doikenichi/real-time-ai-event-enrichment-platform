// Step definitions for the dashboard (ADR-0014: grouped by domain, not by page).
// Each Gherkin line in features/ must match exactly one step here.
import { expect } from "@playwright/test";
import { createBdd } from "playwright-bdd";
import { UNREACHABLE_INGEST_API } from "../support/stack.ts";

const { Given, When, Then } = createBdd();

Given("ingest-api can't be reached", async ({ request }) => {
  // Check the precondition instead of trusting it: asking that address must fail.
  await expect(request.get(`${UNREACHABLE_INGEST_API}/readyz`)).rejects.toThrow();
});

When("Maya opens the home page", async ({ page }) => {
  await page.goto("/");
});

// Day 010 challenge C: your two Then steps go below this line.
