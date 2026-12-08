# Answer sheet: Day 005, challenge B (the dashboard asks ingest-api for its real readiness)

> Verified? **Partly.** Vitest isn't installable in the mentor's sandbox, so the challenge's test file (the three given tests plus the "can't be reached" test below) was run on Node.js 22 with type stripping and a small stand-in for Vitest's `vi.fn` and `expect`: **4 passed**. The function was also run with the real `fetch`: a closed port → `unavailable`; a server that never answers → `unavailable` after 2,004 ms; a server answering 200 → `ready`. `tsc`, Oxlint and `openspec validate` weren't run. Run `lab test b` and `lab check b`.

This builds on drill B: the network part only asks, and hands the status to `stateFromReadyzStatus`.

## The answer
The spec scenario, in `openspec/changes/show-real-readiness/specs/dashboard-status/spec.md`:
```markdown
#### Scenario: an ingest-api that can't be reached is shown as unavailable
- **GIVEN** nothing answers at `ingest-api`'s address (the service is stopped)
- **WHEN** the dashboard checks its state
- **THEN** the state is unavailable
```
Your test, at the TODO in `web/dashboard/lib/fetch-service-state.test.ts`:
```ts
  test("an ingest-api that can't be reached is shown as unavailable", async () => {
    const nobodyThere = vi.fn(async (_url: URL, _init: RequestInit): Promise<Response> => {
      throw new TypeError("fetch failed");
    });

    expect(await fetchServiceState(INGEST_API, nobodyThere)).toBe("unavailable");
  });
```
The code, added under the drill's function in `web/dashboard/lib/readiness.ts`:
```ts
/** Longer than ingest-api's own 0.8 s readiness budget, so a slow 503 still arrives. */
export const READINESS_TIMEOUT_MS = 2000;

/** The part of `fetch` the dashboard needs. The real `fetch` fits it; tests pass a fake. */
export type FetchReadyz = (url: URL, init: RequestInit) => Promise<Response>;

export async function fetchServiceState(
  baseUrl: string,
  fetchReadyz: FetchReadyz = fetch,
): Promise<ServiceState> {
  try {
    const response = await fetchReadyz(new URL("/readyz", baseUrl), {
      signal: AbortSignal.timeout(READINESS_TIMEOUT_MS),
      cache: "no-store",
    });
    return stateFromReadyzStatus(response.status);
  } catch {
    return "unavailable";
  }
}
```
The docs, in `web/dashboard/README.md` (replacing "What it shows"):
```markdown
## Service states
| State | Words on the page | When |
|---|---|---|
| ready | Healthy | `GET /readyz` answered `200` |
| unavailable | Unavailable | a server error (`500`–`599`), no answer within 2 s, or nothing at the address |
| unknown | Unknown | no check yet, or an answer that isn't a readiness answer (for example `404`) |

`fetchServiceState` in `lib/readiness.ts` asks the service; the home page starts using it in the next step.
```

## Line by line
- `READINESS_TIMEOUT_MS = 2000`: one named number, exported so the test can check its relation to `ingest-api`'s 0.8 s. A **timeout budget** that is longer downstream than upstream lets the slower layer's honest answer (`503`) arrive.
- `type FetchReadyz = (url: URL, init: RequestInit) => Promise<Response>`: a **port** in ports-and-adapters words: the narrowest shape the code needs. The global `fetch` accepts more (`string | URL | Request`, optional `init`), so it fits this shape and can be the default.
- `fetchReadyz: FetchReadyz = fetch`: **dependency injection** with a default. The page calls `fetchServiceState(url)`; tests call `fetchServiceState(url, fake)`.
- `async function ... Promise<ServiceState>`: an `async` function always returns a promise; the caller `await`s it.
- `new URL("/readyz", baseUrl)`: joins safely. `"http://ingest-api:8000" + "/readyz"` works too, until someone configures `http://ingest-api:8000/` and gets `//readyz`.
- `signal: AbortSignal.timeout(...)`: `fetch` rejects with a `TimeoutError` when the time is up. Without it, a hung service makes the page hang.
- `cache: "no-store"`: in Next.js 16 a Server Component `fetch` isn't cached by default, but readiness must *never* be reused, so it's said explicitly. It's also a standard `fetch` option, so it does no harm outside Next.js.
- `catch { return "unavailable"; }`: timeout, refused connection, DNS failure: for Maya they all mean "Watchful can't reach it". The catch has no variable because no branch depends on which error.

## Why this way
- **Inject, don't mock the module.** `vi.mock("global fetch")` or `vi.stubGlobal("fetch", ...)` also work, but they change a global for the whole test file, and forgetting to restore it causes order-dependent (flaky) tests. Passing the function in keeps each test self-contained, and it's the same design as `create_app(readiness_checks=...)` in Python (APP calls this the **ports and adapters** pattern).
- **A fake that throws `TimeoutError`, not a real wait.** Fake timers (`vi.useFakeTimers`) could also simulate the 2 s, but they don't control the network. The thrown error is exactly what `fetch` does (MDN), so the test is both fast and faithful.
- **Status code as the contract**, not the body: `ingest-api`'s 200 body still has problem-details fields (Day 003 review), so reading it would couple the dashboard to a body that is about to change.
- **Later:** Phase 4 adds a trace span around this call, and the e2e test (Playwright, `page.route`) fakes a slow API in the browser instead.

## Common mistakes, and what catches them
- **Calling the global `fetch` inside** instead of `fetchReadyz` → every fake is ignored; the tests try the network and fail (`fetch failed` → `unavailable`, so "a ready ingest-api is shown as healthy" fails with `expected 'unavailable' to be 'ready'`).
- **No `signal`** → the timeout test fails on `toBeInstanceOf(AbortSignal)`: the time limit is required, not just handled.
- **`READINESS_TIMEOUT_MS = 500`** → `expected 500 to be greater than 800`.
- **`try` around only part of it**, e.g. `fetchReadyz(...)` outside the `try` → the "can't be reached" test errors with `TypeError: fetch failed` instead of returning a value.
- **`catch (error) { return "unknown"; }`** → both "no answer" tests fail: no answer is not the same as an unexpected answer.
- **`await` forgotten**: `return stateFromReadyzStatus(response.status)` on a promise → `tsc` error (`Property 'status' does not exist on type 'Promise<Response>'`).

## Check yourself
1. Why must the dashboard's time limit be longer than `ingest-api`'s own 0.8 s budget? What would Maya see if it were shorter?
2. Name two ways to give a test control over `fetch`. Why does the injected parameter make tests less likely to be flaky?
3. A teammate wants to show "Unavailable (timed out)" vs "Unavailable (refused)". Which line changes, and what would you test?
