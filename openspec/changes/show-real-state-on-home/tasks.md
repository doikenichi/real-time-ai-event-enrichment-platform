## 1. Spec

- [x] 1.1 (mentor) Add the scenario "the home page shows ingest-api as
      unavailable when it can't be reached"

## 2. Drill: the address (day 007)

- [x] 2.1 Red: `lib/service-address.test.ts`
- [x] 2.2 Green: `serviceAddress` in `lib/service-address.ts`
- [x] 2.3 The blank-address scenario, red then green

## 3. The live status (3.1 and 3.2 on day 007, 3.3 on day 008)

- [x] 3.1 Red: `components/live-service-status.test.tsx`, with the "can't be
      reached" test
- [x] 3.2 Green: `LiveServiceStatus` in `components/live-service-status.tsx`
- [x] 3.3 The home page shows it, with "Unknown" as the placeholder;
      `challenges/day-007/check-home.sh` passes

## 4. Docs (day 008)

- [x] 4.1 `web/dashboard/README.md`: the page shows the real state;
      `INGEST_API_URL`

## 5. Fix (day 008, from the Day 007 review)

- [x] 5.1 Red: the address tests expect the spec's `http://localhost:8000`,
      written out (not `LOCAL_INGEST_API`)
- [x] 5.2 Green: `LOCAL_INGEST_API` is `http://localhost:8000`; README says so;
      `connection()` keeps its reason in a comment
