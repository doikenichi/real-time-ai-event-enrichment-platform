# Guide for Challenge B: the dashboard asks ingest-api for its real readiness

Level 1 (guided). One idea per step, a tiny example on a *different* problem first, then your turn and a check. Commit at every red and green step with `lab save "…"`. Open hints one at a time. Stuck for 10 minutes? Ask Claude or Codex: *"explain step N of day-005 guide-b, don't give me the code"*.

Time: about 28 minutes at your pace, after drill B (9 min). All paths are written from the repo root.

**Fast path** (read the full steps only when you need them):
1. Drill B is done and saved (`lab test b readiness` → 7 passed). Add the scenario "an ingest-api that can't be reached is shown as unavailable" to `openspec/changes/show-real-readiness/specs/dashboard-status/spec.md`.
2. `bash challenges/day-005/setup.sh`, then write that scenario's test at the TODO in `web/dashboard/lib/fetch-service-state.test.ts` → `lab test b fetch-service-state` → **4 failed**. `lab save`.
3. In `web/dashboard/lib/readiness.ts`: `export const READINESS_TIMEOUT_MS`, a `FetchReadyz` type, and `async function fetchServiceState(baseUrl, fetchReadyz = fetch)` with `AbortSignal.timeout` and `try`/`catch` → **4 passed**. `lab save`.
4. `lab check b`, then the "Service states" table in `web/dashboard/README.md`. `lab save`.

---

## Step 1: Your spec refinement (2 min)
Open `openspec/changes/show-real-readiness/specs/dashboard-status/spec.md`, second requirement. Read its three scenarios. Two ways to get no answer at all: **too slow** (a timeout, already there) and **nobody there** (the port is closed, the container is stopped).

**Your turn:** replace the TODO comment with the scenario **"an ingest-api that can't be reached is shown as unavailable"**. GIVEN / WHEN / THEN, like the one above it, in Maya's words, not code. Then delete the TODO comment.

**Check:** `openspec validate show-real-readiness --strict` → `Change 'show-real-readiness' is valid`.

---

## Step 2: New idea 1, a fake passed in (8 min)

**Idea: pass the dangerous part in, then hand the test a fake.** `fetchServiceState` talks to the network. A unit test must not: the network is slow, and you can't make a real server "time out" on demand. So the function takes the thing that talks to the network **as a parameter**. The page passes the real `fetch`; a test passes a **fake** that answers whatever the test needs. This is **dependency injection**, and the fake is a **test double**. You did exactly this in Python on Day 001: `create_app(readiness_checks=[...])` takes its checks as a parameter, and your tests pass fake checks.

Vitest's `vi.fn(...)` wraps a function so it also **records every call** in `.mock.calls` (a **spy**), like Day 002's `checks_called` list, built in.

**Example (a different problem: a weather widget):**
```ts
import { expect, test, vi } from "vitest";

type GetTemperature = (city: string) => Promise<number>;

async function describeWeather(city: string, getTemperature: GetTemperature): Promise<string> {
  const celsius = await getTemperature(city);         // whatever was passed in
  return celsius > 24 ? "hot" : "fine";
}

test("a hot city is described as hot", async () => {
  const fake = vi.fn(async (_city: string) => 30);    // 1. a fake that always says 30 °C
  expect(await describeWeather("Calgary", fake)).toBe("hot");
  expect(fake.mock.calls[0]).toEqual(["Calgary"]);    // 2. how it was called
});
```
1. The `_` in `_city` says "I receive this, but don't use it". The fake has the same shape as the real thing.
2. `.mock.calls[0]` is the first call's arguments, as a list.

**Your turn, part 1:** run the setup. It copies the first three tests into `web/dashboard/lib/fetch-service-state.test.ts`:
```bash
bash challenges/day-005/setup.sh
```
Read the file. Notice:
- `answering(200)` makes a fake fetch that answers with a real `Response` object with that status: what the real `fetch` gives back.
- The timeout test's fake **throws** a `DOMException` named `TimeoutError`. That's what the real `fetch` does when its time limit fires (MDN, `AbortSignal.timeout`). So the test can make a timeout happen instantly, without waiting 2 seconds.
- It also checks `init.signal`: the dashboard must *give* `fetch` a time limit. Without that check, code with no timeout at all could pass.

**Your turn, part 2:** at the TODO, write **`an ingest-api that can't be reached is shown as unavailable`**. Copy the shape of the timeout test. When nothing listens on the port, Node's `fetch` rejects with `new TypeError("fetch failed")`, so that's what your fake throws.

**Check:** `lab test b fetch-service-state`. **Expected:** `4 failed`, each with `fetchServiceState is not a function` (the drill's `lib/readiness.ts` exists, but doesn't export it yet). That's the right reason.
**Commit:** `lab save "failing tests: the dashboard reads ingest-api's real readiness"`

<details><summary>Hint: TypeScript underlines <code>throw</code> in my fake</summary>Give the fake a return type, like the timeout test does: <code>async (_url: URL, _init: RequestInit): Promise&lt;Response&gt; =&gt; { throw … }</code>. Without it, TypeScript decides the fake never returns anything.</details>

---

## Step 3: New idea 2, waiting with a time limit (12 min)

**Idea: `async`/`await`, and a request that gives up.** `fetch(url)` gives back a **promise**: a box that will hold the answer later. Inside an `async` function, `await` waits for the box to fill, without blocking anything else (the same idea as Python's `await`). If the request fails, `await` **throws**, so `try`/`catch` around it turns "no answer" into a value.

A request with no time limit can hang for minutes. `AbortSignal.timeout(ms)` makes a **signal** that fires after `ms` milliseconds. Pass it to `fetch` as `{ signal }`, and `fetch` gives up when it fires, by throwing a `TimeoutError`. It's the TypeScript cousin of your Day 001 `asyncio.timeout(0.8)` in `/readyz`.

**Example (the weather widget, with a real `fetch`):**
```ts
export async function fetchTemperature(city: string, timeoutMs = 1500): Promise<number | null> {
  try {
    const response = await fetch(new URL(`/temp/${city}`, "http://weather:9000"), {
      signal: AbortSignal.timeout(timeoutMs),           // 1. give up after 1.5 s
    });
    const body = (await response.json()) as { celsius: number };
    return body.celsius;
  } catch {
    return null;                                        // 2. too slow, or nobody there
  }
}
```
1. `new URL(path, base)` joins them safely: no doubled or missing `/`.
2. `catch` with no variable: you don't need *which* error, only that there was one.

**Your turn:** in `web/dashboard/lib/readiness.ts`, under the drill's function, add:
- `export const READINESS_TIMEOUT_MS = ...` Pick a value **longer** than `ingest-api`'s own 0.8 s budget (why? see hint 2), and short enough that Maya isn't left waiting.
- `export type FetchReadyz = (url: URL, init: RequestInit) => Promise<Response>;` The shape of the thing passed in. The real `fetch` fits this shape, so it can be the default.
- `export async function fetchServiceState(baseUrl: string, fetchReadyz: FetchReadyz = fetch): Promise<ServiceState>`: ask `new URL("/readyz", baseUrl)` with a timeout signal (add `cache: "no-store"` too: Next.js must never reuse an old answer for readiness), give the answer's `status` to the drill's `stateFromReadyzStatus`, and answer `"unavailable"` when anything throws.

**Check:** `lab test b fetch-service-state` → **4 passed**, and `lab test b` → everything passed.
**Commit:** `lab save "the dashboard reads ingest-api's real readiness"`

<details><summary>Hint 1: "a ready ingest-api" fails with unavailable</summary>Something inside your <code>try</code> throws. Is the URL built with <code>new URL("/readyz", baseUrl)</code>? Is <code>fetchReadyz</code> the one you call, not the global <code>fetch</code>?</details>
<details><summary>Hint 2: why longer than 0.8 s?</summary><code>ingest-api</code> answers <code>/readyz</code> after at most 0.8 s, even when its checks are slow (it answers 503). If the dashboard gave up sooner, it would say "Unavailable" for a service that was about to answer, and it would never see the 503 it was owed.</details>
<details><summary>Hint 3: the time-limit test fails on <code>toBeInstanceOf(AbortSignal)</code></summary>Pass the signal in the second argument: <code>{ signal: AbortSignal.timeout(READINESS_TIMEOUT_MS) }</code>.</details>

**Refactor (optional, 1 min):** is every name clear to someone new? Is there a comment that only repeats the code? Green is enough; stop there.

---

## Step 4: Check and docs (6 min)
```bash
lab check b     # tsc --noEmit and Oxlint: no errors
```
In `web/dashboard/README.md`, replace the "What it shows" paragraph (it still says "degraded", which doesn't exist) with a **"Service states"** table: one row per state, with the words shown on the page (from `lib/service-state.ts`), and which `/readyz` answer gives it (from your spec). Add one line on where the answer comes from (`fetchServiceState`, `lib/readiness.ts`), and that the page starts using it in the next B step.

**Commit:** `lab save "dashboard README: service states"`

**Done when:**
```bash
lab test b                                     # all passed (drill and challenge included)
lab check b                                    # clean
openspec validate show-real-readiness --strict
```
Then compare with `lab answer b`.

---

## Words from today
- **dependency injection:** a function receives its collaborators (here, `fetch`) as parameters instead of reaching for them
- **test double / fake / spy:** a stand-in for a real collaborator in a test; a spy also records how it was called (`vi.fn`)
- **promise, `async`/`await`:** a value that arrives later; `await` waits for it and throws if it failed
- **`AbortSignal.timeout`:** a signal that cancels a request after a time limit
- **boundary value analysis:** testing the values on each edge of a range (from the drill)
