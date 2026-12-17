# Answer sheet: Day 007, challenge B (the home page shows ingest-api's real state)

> Verified? **Yes**, on 2026-12-16, with Python 3.15 (beta 4) and Node.js 26.15: run red and green against the repo, with the results the guide gives. `check-home.sh` ran against a production build next to the real `ingest-api`, with the Google fonts removed from a scratch copy, because the sandbox can't reach fonts.googleapis.com.

## The answer
The scenario (your refinement):
```markdown
#### Scenario: the home page shows ingest-api as unavailable when it can't be reached

- **GIVEN** `ingest-api` is stopped
- **WHEN** Maya opens the home page
- **THEN** the status labelled `ingest-api` shows "Unavailable"
```
The test, in `web/dashboard/components/live-service-status.test.tsx`:
```tsx
  test("the home page shows ingest-api as unavailable when it can't be reached", async () => {
    render(await LiveServiceStatus({ name: "ingest-api", checkState: finding("unavailable") }));

    expect(screen.getByRole("status", { name: "ingest-api" }).textContent).toBe("Unavailable");
  });
```
`web/dashboard/components/live-service-status.tsx`:
```tsx
import { ServiceStatus } from "@/components/service-status";
import { fetchServiceState } from "@/lib/readiness";
import { serviceAddress } from "@/lib/service-address";
import type { ServiceState } from "@/lib/service-state";

type LiveServiceStatusProps = {
  name: string;
  checkState?: (address: string) => Promise<ServiceState>;
};

/** Asks the service for its state, then shows it. Render it inside <Suspense>. */
export async function LiveServiceStatus({
  name,
  checkState = fetchServiceState,
}: LiveServiceStatusProps) {
  const state = await checkState(serviceAddress(process.env.INGEST_API_URL));
  return <ServiceStatus name={name} state={state} />;
}
```
The list in `web/dashboard/app/page.tsx` (plus `import { Suspense } from "react";` and the component's import):
```tsx
          {MONITORED_SERVICES.map((service) => (
            <Suspense
              key={service.name}
              fallback={<ServiceStatus name={service.name} state={service.state} />}
            >
              <LiveServiceStatus name={service.name} />
            </Suspense>
          ))}
```

## Line by line
- `checkState?: …` and `checkState = fetchServiceState`: **dependency injection** with a default. The page uses the real check; tests pass a fake.
- `await checkState(…)`: the component waits here, on the server. The address is read on each visit, not when the app is built.
- `return <ServiceStatus …/>`: finding out and showing are two jobs, in two components.
- `<Suspense fallback=…>`: Next.js sends everything outside it at once, with the fallback in place, then streams the real status in the same response. That's why `check-home.sh` reads "Unknown Healthy".
- `key` is on `<Suspense>`, the outermost element of each item.

## Why this way
- **Server, not browser:** with `useEffect` and `fetch`, the browser would need to reach `ingest-api` (a public address, CORS), and you'd write the loading state by hand.
- **`Suspense`, not a page that waits:** a page that waits shows nothing for up to a second. With `cacheComponents` on, Next.js refuses to build it.
- **No `"use cache"`:** a cached health state would be a lie waiting to happen.
- **"Unknown" as the placeholder:** the spec already had that state for "before the first result". An honest placeholder needs no new word.

## Common mistakes
- Forgetting `await`: the state is a promise, no label matches, and the test says `expected '' to be 'Healthy'`.
- No `<Suspense>`: the build stops with "uncached or runtime data during prerendering", and the page tests can't find the heading.
- Reading `process.env.INGEST_API_URL` in a constant at the top of a file: it's read once, when the file loads, which can be at build time.
- Naming the variable `NEXT_PUBLIC_…`: Next.js then copies its value into the JavaScript sent to every browser.

## Check yourself
1. What does Maya see during the first 300 ms when `ingest-api` takes 800 ms to answer?
2. Which check would catch a page that never calls `LiveServiceStatus`, and why can't the component's tests catch it?
3. Why does the page test use a `fetch` that never answers?
