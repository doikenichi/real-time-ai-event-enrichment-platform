# Practice drill B: what does a `/readyz` answer mean? (≈9 min at your pace)

The warm-up for Challenge B is a real, small piece of the dashboard: one **pure function** (no network, no React) that turns the HTTP status from `ingest-api`'s `GET /readyz` into one of the three states the dashboard already has (`ready`, `unavailable`, `unknown`). Challenge B calls it, so the network code stays short, and the page never has to know HTTP codes.

**Concepts:** equivalence partitioning with a **range** (review from Day 004, now with edges), and `test.each`, which is Vitest's `pytest.mark.parametrize` (review: same idea, TypeScript spelling). No new concepts.
**Start the timer first** (after the warm-up and the C-fix): `lab start 005`, then keep `lab watch b` open in a second terminal.
**Answer sheet:** `lab answer drill-b`, after you've tried.

**Fast path:**
1. `lab test b readiness` → the file fails to load: `lib/readiness.ts` doesn't exist. That's red.
2. Create `web/dashboard/lib/readiness.ts` with `export function stateFromReadyzStatus(status: number): ServiceState` → **4 passed**. `lab save`.
3. Add the edge values to the two `test.each` tables → still green. `lab save`.

## 1. Read the rule and the test (2 min)
Open `openspec/changes/show-real-readiness/specs/dashboard-status/spec.md`, first requirement. Three groups of status codes:

| Group (equivalence class) | Codes | State |
|---|---|---|
| ready | exactly `200` | `ready` |
| a server error | `500` to `599` | `unavailable` |
| anything else | `404`, `301`, `499`, `600`… | `unknown` |

Why is `404` "unknown" and not "unavailable"? A `404` means *something* answered, but not a readiness endpoint: probably a wrong address. Saying "Unavailable" would send Maya to check a service that may be fine. Saying "Unknown" is honest (DOET: feedback must be accurate, or people stop trusting it).

Now open `web/dashboard/lib/readiness.test.ts` (already committed). Notice `test.each([503, 500])("... (%i) ...", (status) => ...)`: one test per value in the list, and `%i` puts the value in the test's name.

**Check:** `lab test b readiness` → `Failed to load` / `Cannot find module './readiness'`. Red for the right reason: the function doesn't exist yet.

## 2. Green (4 min)
Create `web/dashboard/lib/readiness.ts`. It needs:
- `import type { ServiceState } from "./service-state";` (Day 001's type; `import type` because you only use it as a type)
- `export function stateFromReadyzStatus(status: number): ServiceState { ... }` with the three groups, as `if` checks that `return` early, from the most specific group to the least

An example on a different problem (a thermometer reading → a word):
```ts
type Comfort = "cold" | "comfortable" | "hot";

export function comfortFrom(celsius: number): Comfort {
  if (celsius >= 18 && celsius <= 24) return "comfortable"; // a range: both ends included
  if (celsius > 24) return "hot";
  return "cold"; // everything left over
}
```
The return type `Comfort` is a union type: TypeScript refuses `return "warm"`, so a typo can't become a fourth state.

**Check:** `lab test b readiness` → **4 passed**.
**Commit:** `lab save "drill: the state from a /readyz answer"`

<details><summary>Hint: 503 passes but 500 fails</summary>Check the range: does your condition include both <code>500</code> and <code>599</code>? <code>&gt;=</code> and <code>&lt;=</code> include the ends.</details>

## 3. The edges (3 min)
Bugs live on the edges of ranges (`>` where `>=` was meant). For a range, test the **last value inside** and the **first value outside** on each side. QA calls this **boundary value analysis**; it pairs with equivalence partitioning.

**Your turn:** at the TODO, add the edge values to the two `test.each` lists: which two codes are the first and last server errors, and which two are just outside them? Don't add a new test; extend the lists.

**Check:** `lab test b readiness` → **7 passed** (1 + 3 + 3). If an edge fails, the test found a real bug: fix the code, not the test.
**Commit:** `lab save "drill: the edges of a server error"`

<details><summary>Hint: which codes?</summary>Inside: the smallest and largest server errors. Outside: one below the smallest and one above the largest. One of the four is already in a list; add the other three.</details>

**Done when:** `lab test b readiness` → 7 passed, and `lab check b` is clean.
