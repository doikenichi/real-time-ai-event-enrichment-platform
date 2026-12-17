# Answer sheet: Day 007, drill B (which address does the dashboard ask?)

> Verified? **Yes**, on 2026-12-16, with Python 3.15 (beta 4) and Node.js 26.15: run red and green against the repo, with the results the guide gives.

## The answer
`web/dashboard/lib/service-address.ts`:
```ts
/** Where ingest-api runs in the dev container. */
export const LOCAL_INGEST_API = "http://localhost:8000";

/** The address to ask: the configured one, or the local one when nothing is configured. */
export function serviceAddress(configured: string | undefined): string {
  return configured?.trim() || LOCAL_INGEST_API;
}
```
The longer version is just as good:
```ts
export function serviceAddress(configured: string | undefined): string {
  if (configured === undefined || configured.trim() === "") {
    return LOCAL_INGEST_API;
  }
  return configured.trim();
}
```
Your test:
```ts
  test.each(["", "   "])("a blank configured address (%j) counts as not configured", (blank) => {
    expect(serviceAddress(blank)).toBe(LOCAL_INGEST_API);
  });
```

## Line by line (the short version)
- `configured?.trim()`: `?.` (**optional chaining**) calls `trim` only when there is a value; otherwise the result is `undefined`.
- `|| LOCAL_INGEST_API`: `||` takes the right side when the left side is **falsy**. Both `undefined` and `""` are falsy.

## Why this way
- **`||`, not `??`:** `??` (**nullish coalescing**) replaces only `undefined` and `null`. With `??`, an empty text would be kept, and the blank tests fail. Often `??` is the safer choice (it keeps a real `0`); here an empty text really does mean "nothing configured".
- **A parameter, not `process.env` inside:** the function stays *pure*, so its tests need no setup.
- **A default, not an error:** right for local work. Deployed, a missing address should stop the program at start (*fail fast*). That check comes with the deployment phase.

## Common mistakes
- Checking only `=== undefined`: `INGEST_API_URL=` gives `""`, and the blank test catches it.
- `configured || LOCAL_INGEST_API` without `trim`: `"   "` gets through, and the second blank case catches it.

## Check yourself
1. What does `"" ?? "x"` give, and `"" || "x"`?
2. Why is the value's type `string | undefined` and not `string`?
