# Answer sheet: Day 002, drill B (monitored services)

> Verified? Not run here (npm isn't reachable from the mentor's sandbox). Run `lab test b services`: 2 passed.

## The answer
`web/dashboard/lib/services.ts`:
```ts
import type { ServiceState } from "./service-state";

export type MonitoredService = { name: string; state: ServiceState };

export const MONITORED_SERVICES: readonly MonitoredService[] = [
  { name: "ingest-api", state: "unknown" },
];
```
In `lib/service-state.test.ts`: `const states: ServiceState[] = ["ready", "unavailable", "unknown"];`

## Line by line
- `import type`: imports only the type, so nothing is added to the JavaScript bundle. Oxlint and `verbatimModuleSyntax` prefer it.
- `readonly MonitoredService[]`: code can't `push` to the list by accident. The list is configuration, not state.
- `state: "unknown"`: the honest starting point, because nothing has been checked yet.

## Why this way
| Choice | Alternative | Trade-off |
|---|---|---|
| a hard-coded list | fetched from the gateway | a list is enough until Phase 1. When it moves behind an API, the page code stays the same. |
| `readonly T[]` | `as const` | `as const` narrows the names to literal types too. That's useful later for a `ServiceName` union. |

## Check yourself
1. What error do you get if you write `state: "down"`?
2. Why start as `"unknown"` and not `"ready"`?
