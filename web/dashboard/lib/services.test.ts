/**
 * Day 002 · drill B: the services the dashboard watches.
 * RED until you create `lib/services.ts`. Challenge B's home page then imports it.
 */
import { describe, expect, test } from "vitest";

import { MONITORED_SERVICES } from "./services";

describe("monitored services", () => {
  test("ingest-api is monitored", () => {
    const names = MONITORED_SERVICES.map((service) => service.name);

    expect(names).toContain("ingest-api");
  });

  test("every service starts as unknown until its first readiness result", () => {
    for (const service of MONITORED_SERVICES) {
      expect(service.state).toBe("unknown");
    }
  });
});
