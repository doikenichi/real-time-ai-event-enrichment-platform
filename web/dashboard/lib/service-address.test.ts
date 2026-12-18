// @vitest-environment node
/**
 * Day 007 · drill B: which address does the dashboard ask?
 * RED until you create `lib/service-address.ts` with `serviceAddress`.
 * Challenge B's component then calls it with `process.env.INGEST_API_URL`.
 *
 * Scenarios: openspec/changes/show-real-state-on-home/specs/dashboard-status/spec.md
 */
import { describe, expect, test } from "vitest";

import { serviceAddress } from "./service-address";

const DEV_CONTAINER_ADDRESS: string = "http://localhost:8000";

describe("ingest-api's address", () => {
  test("a configured address is used", () => {
    expect(serviceAddress("http://ingest-api:8000")).toBe("http://ingest-api:8000");
  });

  test("with no configured address, the local one is used", () => {
    expect(serviceAddress(undefined)).toBe(DEV_CONTAINER_ADDRESS);
  });

  // TODO (drill B, step 3): "a blank configured address counts as not configured".
  // Two values: an empty text, and a text with only spaces. Use test.each, like Day 005.
  test.each(["   ", ""])("a blank  (%j) configured address counts as not configured", (blank) => {
    expect(serviceAddress(blank)).toBe(DEV_CONTAINER_ADDRESS);
  });
});
