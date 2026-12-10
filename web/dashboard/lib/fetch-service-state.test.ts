// @vitest-environment node
/**
 * Day 005 · Challenge B: the dashboard asks ingest-api's /readyz for the real state.
 * RED until `fetchServiceState` exists in `lib/readiness.ts`.
 *
 * No server runs in these tests. A fake fetch (a "test double") stands in for the network:
 * fetchServiceState takes the function it calls as its second argument, so the test hands it
 * a fake, and the page hands it the real `fetch`.
 *
 * Scenarios: openspec/changes/show-real-readiness/specs/dashboard-status/spec.md
 */
import { describe, expect, test, vi } from "vitest";

import { fetchServiceState, READINESS_TIMEOUT_MS } from "./readiness";

const INGEST_API = "http://ingest-api:8000";

/** A fake fetch that answers with this HTTP status, and records how it was called. */
function answering(status: number) {
  return vi.fn(async (_url: URL, _init: RequestInit) => new Response(null, { status }));
}

describe("the dashboard reads ingest-api's real readiness", () => {
  test("the dashboard asks ingest-api's /readyz", async () => {
    const fakeFetch = answering(200);

    await fetchServiceState(INGEST_API, fakeFetch);

    expect(fakeFetch).toHaveBeenCalledTimes(1);
    const [url] = fakeFetch.mock.calls[0];
    expect(String(url)).toBe("http://ingest-api:8000/readyz");
  });

  test("a ready ingest-api is shown as healthy", async () => {
    expect(await fetchServiceState(INGEST_API, answering(200))).toBe("ready");
  });

  test("an ingest-api that doesn't answer in time is shown as unavailable", async () => {
    // What a real fetch does when its timeout signal fires: it rejects with a TimeoutError.
    const tooSlow = vi.fn(async (_url: URL, _init: RequestInit): Promise<Response> => {
      throw new DOMException("The operation timed out.", "TimeoutError");
    });

    expect(await fetchServiceState(INGEST_API, tooSlow)).toBe("unavailable");

    // ...and the dashboard did give fetch a time limit (otherwise "in time" means nothing).
    const [, init] = tooSlow.mock.calls[0];
    expect(init.signal).toBeInstanceOf(AbortSignal);
    expect(READINESS_TIMEOUT_MS).toBeGreaterThan(800); // longer than ingest-api's own 0.8 s budget
  });

  // TODO (your spec refinement first, then this test):
  //   test("an ingest-api that can't be reached is shown as unavailable", ...)
  // When nothing listens on the port, Node's fetch rejects with TypeError("fetch failed").
    test("an ingest-api that can't be reached is shown as unavailable", async () => {
    // What a real fetch does when there is no response: it rejects with a TypeError.
    const unresponsive = vi.fn(async (_url: URL, _init: RequestInit): Promise<Response> => {
      throw new TypeError("fetch failed");
    });

    expect(await fetchServiceState(INGEST_API, unresponsive)).toBe("unavailable");
  });
});
