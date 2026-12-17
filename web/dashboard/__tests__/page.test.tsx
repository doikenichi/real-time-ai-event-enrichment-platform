/**
 * Day 002 · Challenge B: tests for the "home page shows every monitored service" spec.
 *
 * Each test is named after a scenario in
 * openspec/changes/show-service-status-on-home/specs/dashboard-status/spec.md.
 * RED until app/page.tsx shows the heading and the statuses.
 */
import { render, screen } from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";

import Home from "../app/page";
import { STATE_LABELS } from "../lib/service-state";
import { MONITORED_SERVICES } from "@/lib/services";

// Day 007 (mentor): no real network in unit tests. This fetch never answers, so these tests
// see the page as it is before ingest-api's first answer.
beforeEach(() => {
  vi.stubGlobal(
    "fetch",
    vi.fn(() => new Promise<Response>(() => {})),
  );
});
afterEach(() => {
  vi.unstubAllGlobals();
});

describe("home page", () => {
  test("the home page shows the status of every monitored service", () => {
    render(<Home />);

    expect(screen.getByRole("heading", { level: 1, name: "Watchful" })).toBeDefined();
    // The test reads the words from the labels map, so it doesn't break if you rename "unknown".
    expect(screen.getByRole("status", { name: "ingest-api" }).textContent).toContain(
      STATE_LABELS.unknown,
    );
  });

  // TODO (your spec refinement): add the scenario "the home page shows one status per
  // monitored service" to the spec first, then its test here, named after it.
  // Hint: getAllByRole returns every match, and MONITORED_SERVICES says how many there should be.
  test("the home page shows one status per monitored service", () => {
    render(<Home />);
    const allStatuses: HTMLElement[] = screen.getAllByRole("status");

    const serviceNames = allStatuses.map((serviceStatus: HTMLElement) => {
      return serviceStatus.getAttribute("aria-label");
    });
    expect(allStatuses.length).toBe(MONITORED_SERVICES.length);
    expect(new Set(serviceNames).size).toBe(MONITORED_SERVICES.length);
  });
});
