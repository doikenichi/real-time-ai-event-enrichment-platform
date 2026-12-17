# Day 007 — Review

Reviewed on 2026-12-17 (Alberta time) from PR #30 (merged), your commits `6f5debc` to `9e7fe22`. Review by the scheduled mentor run, with the `code-review-mentor` skill.

| | Challenge | Status |
|---|---|---|
| A-fix | The contract names the right schema for each answer | **done** (planned for Day 008) |
| drill B | `serviceAddress`, configuration from the environment | **done**, with one gap (issue 1 → Day 008 B-fix) |
| B, part 1 | `LiveServiceStatus`, an async component | **done** |
| B, part 2 | The home page shows it behind `<Suspense>`, README | **done** (planned for Day 008) |

You did the whole of Day 007 **and** what I had moved to Day 008, in one sitting. You also told me plainly that it was too much: 120 minutes, difficulty 5 of 5, clarity 1 of 5, stuck at steps 3 and 4, and "the hints did not help". Thank you: that's exactly the feedback I need. **Most of those 120 minutes are my fault**, and I explain why in "Pace" below.

**Checked by running everything:** Python 3.15 (beta 4) and, because Node.js 26 couldn't be downloaded here today, Node.js 22.23. `pytest` 36 passed, Vitest 28 passed, and `check-home.sh` printed `ok … Unknown Healthy` and `ok … Unknown Unavailable` against a production build next to the real `ingest-api` (Google Fonts removed from a scratch copy, because the sandbox can't reach them).

## Warm-up
No results were recorded for the Day 007 warm-up (`d007-q1` to `d007-p1`), and `lab feedback` says it took **30 minutes**, twice the 15-minute limit. Today's warm-up is shorter, and it re-asks two of yesterday's items. After it, record it in one line: `lab warmup missed q2 correct rest`.

## What went well
- **You found a real production bug with a real check.** `LiveServiceStatus` has a line the guide never mentioned: `await connection()` (`web/dashboard/components/live-service-status.tsx`, line 16), with a `vi.mock("next/server")` in the test so it still runs in Vitest. I removed that line in a scratch copy and ran `check-home.sh`: both cases printed **`Unavailable`**, even with `ingest-api` up. The page had been frozen at build time. You noticed, found the Next.js function made for this, and kept the tests green. That's debugging across the build and the runtime, which many experienced developers find hard.
- **The A-fix is exactly right**, in one commit: `202` got its `content`, and `422` got `ValidationProblem` back. The contract test turned green for the right reason.
- **Red commits on both steps:** `46193e5` (drill) and `0d2a5ee` (B) hold only tests. And `e91083d` shows you handled `undefined`, `""` and spaces in one condition.
- **`Readonly<…>` props** (`service-status.tsx`, `live-service-status.tsx`): you added them yourself. It's a good TypeScript habit: a component must never change its props.
- **The README and the living spec say what the code does now**, including what Maya sees while the page waits.

## Issues

### 1. The tests compare the constant with itself (Day 008 B-fix, ≈8 min)
The spec says: with no address, use `http://localhost:8000`. In `web/dashboard/lib/service-address.ts`:
```ts
export const LOCAL_INGEST_API: string = process.env.LOCAL_INGEST_API || "";
```
So with no address, the dashboard uses an **empty** address, and the README now says so. All four tests still pass. Why? They check `toBe(LOCAL_INGEST_API)`: the expected value comes from the code under test. Whatever `LOCAL_INGEST_API` holds, the test agrees. A test like that is called a **tautological test**: it can't fail.

**Half of this is my fault:** I wrote those two `toBe(LOCAL_INGEST_API)` lines in the starter test. Day 008's B-fix makes the test name the spec's value, sees it go red, and fixes the constant.

**Why it mattered on the real page:** with an empty address, the fetch fails **instantly** during `next build`, so Next.js thought the answer was ready and baked "Unavailable" into the static page. That's what `connection()` saved you from. With the spec's address it doesn't happen (I checked): a fetch to a real address is treated as "wait for a visitor". **Keep `connection()` anyway.** The [Next.js docs](https://nextjs.org/docs/app/api-reference/functions/connection) say it's for exactly this: "render this per visit", without relying on how the fetch fails.

### 2. Small
- `test.each(["", " "])`: the drill asked for `"   "` and `%j` in the name, so the report shows *which* value failed. One space works; the name is the real gap. It's in the B-fix.
- `openspec/changes/show-real-state-on-home/tasks.md`: no box ticked. Tick them in the B-fix; I archive the change after Day 008 merges.
- The feedback row says challenge **C**, but you did B. No problem; I read it as B.
- Interview drill: no answer yet. It's optional; the question stays in the bank.

**Security checklist:** no secrets. `INGEST_API_URL` is read on the server only, and isn't named `NEXT_PUBLIC_…`, so the address never reaches Maya's browser. Next.js 16.5.2 (the 15 December security release) is in.
**UX checklist:** feedback is immediate and honest ("Unknown" until the answer arrives); text, not colour alone; one conceptual model (the same three words). The B-fix restores the honest default.

## Reference solutions
Everything is done, so only comparisons: `lab answer drill-b 007`, `lab answer b 007`, `lab answer a-fix 007`. Two differences worth a look:
- The sheet's `serviceAddress` is one line: `return configured?.trim() || LOCAL_INGEST_API;`. Yours (`!configured || configured.trim() === ""`) makes the same decision and reads more plainly. One small difference: the sheet also trims the address it returns, so `" http://x "` becomes `"http://x"`; yours returns it with the spaces.
- The sheet has no `connection()`, because with the spec's address it isn't needed. Yours is the more robust page; see issue 1.

## Industry insight
Tautological tests are a known **test smell**, and they're becoming common because coding assistants write them: asked to "make the test pass", an assistant may replace a literal expected value with a call to the code under test. Teams catch them two ways. In review: "where does this expected value come from?" And with **mutation testing** (Stryker for TypeScript, mutmut for Python): a tool changes the code on purpose, say `"http://localhost:8000"` into `""`, and reports every change no test noticed. In a QA interview: *"Coverage says a line ran. Mutation testing says a test would notice if it were wrong."*

## Pace
Your feedback first: **120 minutes**, difficulty 5, clarity 1, stuck at steps 3 and 4, "the hints did not help", energy low, warm-up 30 minutes. No timer (`lab start` wasn't run), so the split below comes from your commits, scaled to your 120 minutes.

| Challenge | Expert min | Planned (at 12) | Reported | Commits (scaled) | Pace factor |
|---|---|---|---|---|---|
| A-fix | 0.25 | 3 | — | ≈10 (before your first commit) | 40 |
| drill B | 1 | 12 | — | 34 (`04:11` → `04:45`) | 34 |
| B, parts 1 and 2 | 3 | 36 | — | 76 (`04:45` → `06:01`) | 25 |
| **Day** | **4.25** | **51** | **120** | 120 | **28.2** |

- **Pace factor 28.2** (Day 006: 14.5). `plan_with` is now **15.7** (days 005–007). Day 008 is planned at **16**: three small pieces, ≈28 minutes.
- **Why so slow, honestly:** step 3 asked for two new ideas at once (an `async` component *and* a default that is a function), and step 4 hid a trap the guide didn't know about: the empty address froze the page at build time, and no hint covered it. That's an instruction problem, not yours. The `connection()` hunt alone is probably 20 of those minutes.
- **TDD:** red commits on the drill and on B; green steps one commit each. 
- **Answer sheets opened:** none. Everything above is your own work.
- **Going faster, next fix to try:** `lab start 008` before the drill. Without the timer I can only guess where the time went. And if a step takes 15 minutes, stop and write `feedback:` on the PR; I'd rather split a step than lose your evening.

## Learning progress
- **Applied without help:** contract files (the A-fix), red commits, handling `undefined` and blank in one condition, `Readonly` props.
- **Applied with struggle:** an async Server Component, a `<Suspense>` placeholder. They stay **new** in the concept ladder, and come back in small doses.
- **New today, by yourself:** build time versus request time (`connection()`).
- **Levels:** unchanged (A 2, B 1, C 2). B stays at 1 because of clarity 1. A is one clean challenge from level 3: today's.
