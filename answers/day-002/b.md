# Answer sheet: Day 002, Challenge B (home page)

> Verified? Not run here (npm isn't reachable from the mentor's sandbox). Written against the starter `page.test.tsx`. Run `lab test b` to confirm.

## The answer
`web/dashboard/app/page.tsx`:
```tsx
import { ServiceStatus } from "@/components/service-status";
import { MONITORED_SERVICES } from "@/lib/services";

import styles from "./page.module.css";

export default function Home() {
  return (
    <main className={styles.main}>
      <h1>Watchful</h1>
      <ul aria-label="Services">
        {MONITORED_SERVICES.map((service) => (
          <li key={service.name}>
            <ServiceStatus name={service.name} state={service.state} />
          </li>
        ))}
      </ul>
    </main>
  );
}
```
Your scenario's test:
```tsx
test("the home page shows one status per monitored service", () => {
  render(<Home />);

  expect(screen.getAllByRole("status")).toHaveLength(MONITORED_SERVICES.length);
});
```
The spec scenario: *GIVEN the monitored services are listed in `MONITORED_SERVICES`, WHEN Maya opens the home page, THEN there is exactly one status per monitored service, labelled with its name.*

The Day 001 "unknown" scenario, corrected: *GIVEN no readiness result for `ingest-api` has arrived yet, WHEN the status indicator renders, THEN a status labelled `ingest-api` shows the text "Unknown".* Use your exact label.

## Line by line
- No `"use client"`: the page has no state or effects, so it stays a **Server Component**. Vitest can render it because it's synchronous.
- `<ul aria-label="Services">`: a list is announced as "list, 1 item" by screen readers, and the label names it.
- `key={service.name}`: names are unique and stable. Never use the array index as the key when items can be reordered.
- The test reads `MONITORED_SERVICES.length`, so adding a service doesn't break the test, but a duplicate or a missing status does.

## Common mistakes
- Keeping `next/image` and the template links: it doesn't break the test, but the template is noise that Maya would see.
- `getByRole("status")` with two services: it throws "found multiple elements". `getAllByRole` is the right query.
- The `key` on `ServiceStatus` instead of on the `<li>`: React wants it on the element that `map` returns.

## Check yourself
1. Why can Vitest render this page, but not an `async` one?
2. What does React do differently with and without stable keys?
3. Which Norman principle does "Unknown" serve?
