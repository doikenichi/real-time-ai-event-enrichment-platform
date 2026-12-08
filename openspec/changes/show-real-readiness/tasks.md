# Tasks (Day 005, drill B and challenge B)

## 1. Drill B
- [ ] 1.1 Create `web/dashboard/lib/readiness.ts` with `stateFromReadyzStatus`; `lab test b readiness` passes
- [ ] 1.2 Add the boundary values (`499`, `500`, `599`, `600`) to the drill's `test.each` tables, and keep them green

## 2. Spec
- [ ] 2.1 Add the scenario "an ingest-api that can't be reached is shown as unavailable"; `openspec validate show-real-readiness --strict` passes

## 3. Tests (red)
- [ ] 3.1 `bash challenges/day-005/setup.sh` adds `web/dashboard/lib/fetch-service-state.test.ts` (3 tests, a fake fetch made with `vi.fn`)
- [ ] 3.2 Write the test "an ingest-api that can't be reached is shown as unavailable", and see it fail

## 4. Code (green → refactor)
- [ ] 4.1 `fetchServiceState(baseUrl, fetchReadyz = fetch)` and `READINESS_TIMEOUT_MS` in `lib/readiness.ts`: `async`/`await`, `new URL("/readyz", baseUrl)`, `AbortSignal.timeout(...)`, `try`/`catch` → unavailable
- [ ] 4.2 `lab check b` (`tsc` and Oxlint) clean

## 5. Docs
- [ ] 5.1 `web/dashboard/README.md`: a "Service states" table (state, words shown, which `/readyz` answer gives it)
