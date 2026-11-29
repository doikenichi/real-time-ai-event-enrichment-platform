# Tasks

## 0. Carried over from Day 001
- [ ] 0.1 In `add-dashboard-service-status`, the "unknown" scenario says *before the first result*, with the exact words the code shows; then `openspec archive add-dashboard-service-status`

## 1. Spec
- [ ] 1.1 Add the "one status per monitored service" scenario; `openspec validate show-service-status-on-home --strict` passes

## 2. Tests (red)
- [ ] 2.1 Drill B: `lib/services.test.ts` runs and fails, then passes
- [ ] 2.2 `__tests__/page.test.tsx` runs and fails; write the test for your new scenario

## 3. Code (green → refactor)
- [ ] 3.1 `app/page.tsx` renders the heading and maps `MONITORED_SERVICES` to `ServiceStatus`, each with a `key`
- [ ] 3.2 `lab check b` is clean

## 4. Docs
- [ ] 4.1 `web/dashboard/README.md`: how to run, how to test, and what the home page shows
