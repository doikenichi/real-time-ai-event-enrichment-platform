// The e2e suite (ADR-0014): Gherkin features in features/, step definitions in steps/.
// `bddgen` turns each feature into a Playwright test in .features-gen/, then Playwright runs it.
import { defineConfig, devices } from "@playwright/test";
import { defineBddConfig } from "playwright-bdd";
import { DASHBOARD_PORT, DASHBOARD_URL, UNREACHABLE_INGEST_API } from "./support/stack.ts";

const testDir = defineBddConfig({
  features: "features/**/*.feature",
  steps: "steps/**/*.ts",
});

export default defineConfig({
  testDir,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  reporter: [
    ["list"],
    ["html", { open: "never" }],
    ["junit", { outputFile: "test-results/junit.xml" }],
  ],
  use: {
    baseURL: DASHBOARD_URL,
    trace: "retain-on-failure",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  // Starts its own dashboard on port 3100, told that ingest-api lives where nothing listens.
  // `next dev` for now (fast, works offline); CI will test the production build (ROADMAP Phase 0).
  // Don't run `stack.sh web` at the same time: Next.js allows one dev server per folder.
  webServer: {
    command: `pnpm --dir ../../web/dashboard exec next dev -p ${DASHBOARD_PORT}`,
    url: DASHBOARD_URL,
    env: { INGEST_API_URL: UNREACHABLE_INGEST_API },
    reuseExistingServer: false,
    timeout: 120_000,
  },
});
