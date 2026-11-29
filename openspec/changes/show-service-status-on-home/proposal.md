# Show service status on the home page

## Why
The `ServiceStatus` component exists (Day 001), but nobody can see it: the home page is still the Next.js template. F2 (wave 1) is "live detections and service status on the dashboard", and its first visible step is Maya (J1) opening Watchful and seeing whether the platform is up.

## What changes
- `lib/services.ts`: the typed list of monitored services, starting with `ingest-api`
- The home page (`app/page.tsx`) shows a "Watchful" heading and one `ServiceStatus` per monitored service
- Until the first readiness result arrives, each service shows the "unknown" words (real readiness data comes in Phase 1)
- The template content (logos and links) is removed

## Impact
- Capability: `dashboard-status`
- Code: `web/dashboard/app/page.tsx`, `web/dashboard/lib/services.ts`
- Docs: `web/dashboard/README.md`
