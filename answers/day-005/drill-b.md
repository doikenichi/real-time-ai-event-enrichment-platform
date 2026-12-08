# Answer sheet: Day 005, drill B (what does a `/readyz` answer mean?)

> Verified? **Partly.** Vitest isn't installable in the mentor's sandbox (no package network), so the drill's test file was run on Node.js 22 with type stripping and a small stand-in for Vitest's `describe`, `test`, `test.each` and `expect`: **7 passed** with the edge values below (8 with the extra `301`). `tsc` and Oxlint weren't run. Run `lab test b readiness` → 7 passed, and `lab check b`.

## The answer
`web/dashboard/lib/readiness.ts`:
```ts
import type { ServiceState } from "./service-state";

export function stateFromReadyzStatus(status: number): ServiceState {
  if (status === 200) return "ready";
  if (status >= 500 && status <= 599) return "unavailable";
  return "unknown";
}
```
The edges, in `web/dashboard/lib/readiness.test.ts`:
```ts
  test.each([503, 500, 599])("a server error (%i) shows the service as unavailable", ...
  test.each([404, 499, 600])("an answer that isn't a readiness answer (%i) shows unknown", ...
```

## Line by line
- `import type { ServiceState }`: only the type is used, so `import type` says so; type stripping (and `tsc` with `verbatimModuleSyntax`) removes it completely from the running code.
- `(status: number): ServiceState`: the return type is the Day 001 union. If you wrote `return "down"`, `tsc` would refuse it: the union is a **constraint** (DOET's word) on what the page can ever show.
- `if (status === 200) return "ready";`: the most specific group first. `===` compares without type conversion (always use it in TypeScript).
- `status >= 500 && status <= 599`: a closed range, both ends included. This line is where the edge tests earn their place.
- `return "unknown";`: everything left over. The order of the `if`s makes this the "else" without writing `else`.

## Why this way
- **A pure function first.** No network, no React, so 7 tests run in milliseconds, and the network code in challenge B shrinks to "ask, then call this".
- **Three classes, not two.** A `404` is *an* answer, but not a readiness answer (probably the wrong address). "Unavailable" would send Maya to check a service that may be fine; "Unknown" is honest feedback (DOET ch. 1).
- **Alternatives:** `response.ok` (true for 200–299) would call a `204` or a `200` from the wrong server "ready"; a `switch` with `case 500: case 501: …` can't express a range. A lookup `Record<number, ServiceState>` works for exact codes only.
- **Industry terms:** equivalence partitioning, boundary value analysis, pure function, total function (every input has an answer).

## Common mistakes, and what catches them
- `status > 500` (forgot `=`) → the `500` row fails: `expected 'unknown' to be 'unavailable'`.
- `status < 599` → the `599` edge fails; that's exactly why you added it.
- `return response.ok ? "ready" : "unavailable"` style logic (`status >= 200 && status < 300`) → nothing in today's tables catches it; a `204` row would. Edges come from the spec, so read the spec's numbers.
- Adding edge values as **new tests** instead of rows → it works, but the tables say "these are the same rule" better.

## Check yourself
1. Which two codes are the edges *outside* the server-error class, and why test both?
2. Why is `404` unknown rather than unavailable? Who would be misled by the other choice?
3. If `ingest-api` one day answers `/readyz` with `204 No Content` when ready, what changes: the spec, the test, or the code first?
