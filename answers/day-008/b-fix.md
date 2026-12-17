# Answer sheet: Day 008, B-fix (the address test names the spec's value)

> Verified? **Yes**, on 2026-12-17, with Node.js 22.23 (Node.js 26 couldn't be downloaded in the sandbox): `lab test b service-address` → 3 failed | 1 passed (`expected '' to be 'http://localhost:8000'`), then 28 passed; `tsc` and Oxlint clean. `check-home.sh` → 2 × ok with the fix, and also with `connection()` removed.

## The answer
`web/dashboard/lib/service-address.test.ts`:
```ts
import { describe, expect, test } from "vitest";

import { serviceAddress } from "./service-address";

// The spec's value, written out: the expected value must not come from the code under test.
const DEV_CONTAINER_ADDRESS = "http://localhost:8000";

describe("ingest-api's address", () => {
  test("a configured address is used", () => {
    expect(serviceAddress("http://ingest-api:8000")).toBe("http://ingest-api:8000");
  });

  test("with no configured address, the local one is used", () => {
    expect(serviceAddress(undefined)).toBe(DEV_CONTAINER_ADDRESS);
  });

  test.each(["", "   "])("a blank configured address (%j) counts as not configured", (blank) => {
    expect(serviceAddress(blank)).toBe(DEV_CONTAINER_ADDRESS);
  });
});
```
`web/dashboard/lib/service-address.ts`, first line:
```ts
export const LOCAL_INGEST_API = "http://localhost:8000";
```
`web/dashboard/components/live-service-status.tsx`:
```tsx
  // Render per visit. Without it, a fetch that fails fast during `next build`
  // can be frozen into the static page as "Unavailable" (Day 007 review).
  await connection();
```
`web/dashboard/README.md`: "When it is not set, or blank, the dashboard asks `http://localhost:8000`, where `ingest-api` runs in the dev container."

## Line by line
- `const DEV_CONTAINER_ADDRESS = "http://localhost:8000"`: the **test oracle** is the spec, copied as text. If someone changes the constant in the code, this test notices.
- The import no longer takes `LOCAL_INGEST_API`: the test shouldn't even be able to see it.
- `"   "` and `(%j)`: the report prints `a blank configured address ("   ") counts as …`, so you see which case failed.
- `LOCAL_INGEST_API = "http://localhost:8000"`: a fixed default. Reading `process.env.LOCAL_INGEST_API` added a second, undocumented setting, and its own default was empty.

## Why this way
- A test's expected value must come from **outside** the code under test: the spec, a worked example, a hand calculation. Otherwise it's a **tautological test**.
- Is it bad to share a constant between test and code? For values the spec *defines*, yes: the test must state them. For values that are just names (a CSS class, an enum key), sharing is fine, because the test isn't about the value.
- **`connection()` stays**, because the requirement is "ask on every visit". With the spec's address, the build would wait anyway; `connection()` makes that true on purpose, not by luck. The [Next.js docs](https://nextjs.org/docs/app/api-reference/functions/connection) describe it as waiting for a real request before rendering.

## Common mistakes
- Changing only one of the three assertions: the `test.each` ones still compare with the constant.
- Keeping `LOCAL_INGEST_API` in the import: Oxlint or `tsc` reports an unused import.
- Fixing the code first: then you never see the test go red, and you don't know it can.

## Check yourself
1. Before the fix, `LOCAL_INGEST_API` was `""` and every test was green. Why?
2. What would mutation testing have reported about `service-address.ts`?
3. Why did an empty default freeze the page at build time, while `http://localhost:8000` didn't?
