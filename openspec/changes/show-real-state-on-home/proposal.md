## Why
Maya opens the dashboard in the morning (journey J1) and reads "Unknown", whatever `ingest-api` is really doing: the page shows a fixed value. `fetchServiceState` can find the real state since Day 005, but nothing calls it. A status nobody can trust is worse than no status.

## What Changes
- The home page asks `ingest-api` for its real state on every visit, at the address in `INGEST_API_URL` (the local address when it isn't set).
- The page doesn't wait for the answer: it shows "Unknown" at once, then replaces it with the real state.

## Impact
- Affected specs: `dashboard-status`
- Affected code: `web/dashboard/lib/service-address.ts` (new), `web/dashboard/components/live-service-status.tsx` (new), `web/dashboard/app/page.tsx`
- Not included: refreshing the state while the page is open (live updates arrive with the `gateway`, Phase 1), and the Playwright e2e scenario (next C challenge)
