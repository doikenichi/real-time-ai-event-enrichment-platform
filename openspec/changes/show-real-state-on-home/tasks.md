## 1. Spec
- [ ] 1.1 Add the scenario "the home page shows ingest-api as unavailable when it can't be reached"

## 2. Drill: the address
- [ ] 2.1 Red: `lib/service-address.test.ts`
- [ ] 2.2 Green: `serviceAddress` in `lib/service-address.ts`
- [ ] 2.3 The blank-address scenario, red then green

## 3. The live status
- [ ] 3.1 Red: `components/live-service-status.test.tsx`, with your scenario's test
- [ ] 3.2 Green: `LiveServiceStatus` in `components/live-service-status.tsx`
- [ ] 3.3 The home page shows it, with "Unknown" as the placeholder; `challenges/day-007/check-home.sh` passes

## 4. Docs
- [ ] 4.1 `web/dashboard/README.md`: the page shows the real state; `INGEST_API_URL`
