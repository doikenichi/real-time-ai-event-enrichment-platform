# Show ingest-api's real readiness

> Planned for Day 005, drill B and challenge B (feature **F2**, wave 1, journey step **J1**). Day 002 put a status on the home page, but it always says "Unknown". This change adds the part that asks `ingest-api` for the truth. Wiring it into the page, with the address from configuration, is the next B step.

## Why
Maya opens Watchful at 07:30 on her phone (J1). Before she trusts "no entry", she needs to know it was really watching. A status that always says "Unknown" tells her nothing. A status that says "Healthy" while `ingest-api` is down is worse: it is a false reassurance. The dashboard needs to ask `GET /readyz` and translate the answer into the three words it already has, honestly, including when no answer comes back.

## What changes
- A pure function maps a `/readyz` HTTP status to a service state: `200` → ready, a server error (`5xx`) → unavailable, anything else → unknown (drill B)
- `fetchServiceState(baseUrl, fetch)` asks `<baseUrl>/readyz` with a time limit, and answers unavailable when the request fails or takes too long (challenge B). The function it calls is passed in, so tests use a fake and the page uses the real `fetch`

## Out of scope
- Calling it from the home page, and `INGEST_API_URL` configuration (next B step, with a Playwright e2e scenario once `tests/e2e` exists)
- Refreshing the status every few seconds, and showing when it was last checked (later, with the camera-health service, F11)
- Reading the `/readyz` body: the status code is the contract

## Impact
- Capability: `dashboard-status`
- Code: new `web/dashboard/lib/readiness.ts` (drill B and challenge B)
- Docs: `web/dashboard/README.md` (what each state means, and where it comes from). The C4 container diagram's dashboard → ingest-api `GET /readyz` arrow comes with the next B step, when the page really makes the call
