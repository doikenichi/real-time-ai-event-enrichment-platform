// @vitest-environment node
/**
 * Day 005 · drill B: which state does an answer from /readyz mean?
 * RED until you create `lib/readiness.ts` with `stateFromReadyzStatus`.
 * Challenge B's `fetchServiceState` then calls it, so the page never has to know HTTP codes.
 *
 * Scenarios: openspec/changes/show-real-readiness/specs/dashboard-status/spec.md
 */
import { describe, expect, test } from "vitest";

import { stateFromReadyzStatus } from "./readiness";

describe("the state from a /readyz answer", () => {
  test("a ready answer shows the service as healthy", () => {
    expect(stateFromReadyzStatus(200)).toBe("ready");
  });

  // test.each is Vitest's pytest.mark.parametrize: one test per row, the row's value in the name.
  test.each([503, 500, 599])("a server error (%i) shows the service as unavailable", (status) => {
    expect(stateFromReadyzStatus(status)).toBe("unavailable");
  });

  test.each([404])("an answer that isn't a readiness answer (%i) shows unknown", (status) => {
    expect(stateFromReadyzStatus(status)).toBe("unknown");
  });

  // TODO (drill B, step 3): add the boundary values to the two tables above.
  // Where does "a server error" start and stop? Add the last code on each side of each edge.
  test.each([499, 600])("an answer that isn't a readiness answer (%i) shows unknown", (status) => {
    expect(stateFromReadyzStatus(status)).toBe("unknown");
  });
});
