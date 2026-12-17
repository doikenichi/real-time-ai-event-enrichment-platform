/**
 * Day 007 · Challenge B: the status that asks ingest-api before it renders.
 * RED until you create `components/live-service-status.tsx`.
 *
 * LiveServiceStatus is an async function that returns JSX, so a test can await it like any
 * other async function, then render the result. No network: the check is a fake (Day 005).
 *
 * Scenarios: openspec/changes/show-real-state-on-home/specs/dashboard-status/spec.md
 */
import { render, screen } from "@testing-library/react";
import { afterEach, describe, expect, test, vi } from "vitest";

import type { ServiceState } from "@/lib/service-state";

import { LiveServiceStatus } from "./live-service-status";

vi.mock("next/server", () => ({
  connection: vi.fn().mockResolvedValue(undefined),
}));

/** A fake check that always finds this state, and records which address it was given. */
function finding(state: ServiceState) {
  return vi.fn(async (_address: string): Promise<ServiceState> => state);
}

afterEach(() => {
  vi.unstubAllEnvs();
});

describe("the live status of ingest-api", () => {
  test("the home page shows ingest-api as healthy when it is ready", async () => {
    vi.stubEnv("INGEST_API_URL", "http://ingest-api:8000"); // set for this test only
    const checkState = finding("ready");

    render(await LiveServiceStatus({ name: "ingest-api", checkState }));

    expect(screen.getByRole("status", { name: "ingest-api" }).textContent).toBe("Healthy");
    expect(checkState.mock.calls).toEqual([["http://ingest-api:8000"]]); // asked once, there
  });

  test("the home page shows ingest-api as unavailable when it can't be reached", async () => {
    vi.stubEnv("INGEST_API_URL", "http://ingest-api:8000"); // set for this test only
    const checkState = finding("unavailable");

    render(await LiveServiceStatus({ name: "ingest-api", checkState }));

    expect(screen.getByRole("status", { name: "ingest-api" }).textContent).toBe("Unavailable");
    expect(checkState.mock.calls).toEqual([["http://ingest-api:8000"]]); // asked once, there
  });
});
