# Answer sheet: Day 009, B-fix (one setting for ingest-api's address; the README tells the truth)

> Verified? **Yes**, on 2026-12-18, with Node.js 22.23 (Node.js 26 couldn't be downloaded in the sandbox): with the two changes below, `vitest` → 28 passed (unchanged: a refactor), and `bash challenges/day-009/check.sh b-fix` → 2 × ok. Without them, the check gives 2 × FAIL.

## The answer
`web/dashboard/lib/service-address.ts`, first line:
```ts
export const LOCAL_INGEST_API: string = "http://localhost:8000";
```

`web/dashboard/README.md`, the paragraph about `INGEST_API_URL` (any wording that says the same is fine):
```markdown
`INGEST_API_URL` is the base address of ingest-api (e.g.
`http://localhost:8000`). When it is not set, the dashboard falls back to
`http://localhost:8000`, where `challenges/day-009/stack.sh api` starts it, so
a local ingest-api needs no setting. If nothing answers there, the service shows
as "Unavailable". Set it to point at another instance:
```

## Line by line
- `"http://localhost:8000"`: the spec's default, as plain text. `process.env.LOCAL_INGEST_API ||` is gone, so there is **one** setting for the address (`INGEST_API_URL`, read in `live-service-status.tsx` and passed to `serviceAddress`), and one fixed fallback.
- The README now says the two things a reader needs: where the default points, and the one case where the page shows "Unavailable".

## Why this way
- **One setting per value** (twelve-factor config). Two environment variables for one address means two places to check when the page looks at the wrong service, and one of them isn't documented anywhere.
- **A refactor changes the code, not the behaviour.** The tests from Day 008 already expect `http://localhost:8000` written out, so they stay green, and they would go red if you mistyped the address. That's the job of tests during a refactor: a safety net.
- **Alternative:** delete `LOCAL_INGEST_API` and write the address inside `serviceAddress`. Also fine; a named constant documents what the value *is*.

## Common mistakes
- Keeping the `||`: `"" || "http://localhost:8000"` still works, but the environment variable is still read. The check looks for `process.env.LOCAL_INGEST_API`.
- Fixing the first half of the README sentence and keeping "so the service will show as Unavailable": the same drift as Day 008.
- A typo in the address (`localhost:800`): the test "with no configured address, the local one is used" goes red. Good: that's the test doing its job.

## Check yourself
1. Why did the tests stay green? What would it mean if one went red during a refactor?
2. A teammate sets `LOCAL_INGEST_API=http://staging:8000`. Before and after your change, where does the page look?
3. Where is `INGEST_API_URL` read? (Hint: not in `service-address.ts`.)
