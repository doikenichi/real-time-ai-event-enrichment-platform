# Practice drill B: the services the dashboard watches (≈5 min at your pace)

This warm-up for Challenge B builds a real piece of the dashboard: the typed list of services that Watchful monitors. Challenge B's home page then shows one status per entry, so this drill shortens the challenge.

**Concepts:** union types and `Record` (review), and an **array of objects with a type**, which is new.
**Answer sheet:** `lab answer drill-b`, after you've tried.

## Setup (0 min)
Run `bash challenges/day-002/setup.sh`. It copies this drill's failing test to `web/dashboard/lib/services.test.ts`, and Challenge B's test to `web/dashboard/__tests__/page.test.tsx`.

Run `lab test b services`. **Expected:** red, because `./services` doesn't exist.

## 1. Fix yesterday's gap first (1 min)
In `lib/service-state.test.ts`, the test "every state has words" lists only `"ready"` and `"unavailable"`. Add `"unknown"`. Then run `lab test b service-state`: 3 passed. **Commit:** `lab save "every state has words, including unknown"`

## 2. The idea: a list of typed objects (1 min, reading)
An example on a different problem, a café's opening hours:
```ts
type Weekday = "mon" | "tue" | "wed";

export type OpeningHours = { day: Weekday; opensAt: string };

export const HOURS: readonly OpeningHours[] = [
  { day: "mon", opensAt: "07:00" },
  { day: "tue", opensAt: "07:30" },
];
```
- `OpeningHours[]` is "an array of `OpeningHours`". `readonly` stops code from pushing to it by accident.
- Each object must match the type: a typo such as `day: "mnday"` is a compile error.

## 3. Your turn (3 min)
Create `web/dashboard/lib/services.ts` that exports:
1. a type `MonitoredService` with a `name` (a string) and a `state` (the `ServiceState` from `./service-state`, imported with `import type`)
2. a constant `MONITORED_SERVICES`: a read-only array with one entry for `ingest-api`, in the state that means "no result yet"

**Done when:** `lab test b services` → 2 passed. **Commit:** `lab save "the dashboard monitors ingest-api"`

## How Challenge B uses it
In `guide-b.md`, step 3, the home page imports `MONITORED_SERVICES` and shows one `ServiceStatus` per entry.
