# Day 005 — Review

Reviewed on 2026-12-10 (Alberta time) from PR #24 (merged), commits `223de07` to `9ce94d1`. Review by the scheduled mentor run, with the `code-review-mentor` skill.

| | Challenge | Status |
|---|---|---|
| C-fix | "How changes land" in the root `README.md` | **partial**: the wrong text was moved (finished for you, see issue 4) |
| C-explore | Exploratory session: `POST /events`, Antisocial tour | **done**, thin: one real bug found, the 202 bug missed, debrief too short |
| drill B | The state from a `/readyz` answer, with boundary values | **done** |
| B | The dashboard asks `ingest-api`'s `/readyz` for its real state | **done**, with a docs fix (issue 1) |

The TypeScript was read line by line and checked against the answer sheet, which was run on Node.js with type stripping on Day 005. This sandbox has no `pnpm` registry access, so `lab test b` wasn't re-run here.

## Warm-up
`warmup_results.csv` now has rows. Thank you: that's the first warm-up the plan can learn from. From the first Day 005 batch you missed **q3** (testing both sides of an allow-list) and **q5** (a published schema is a promise, DDIA ch. 5), and got the other 11 right. Both come back in today's warm-up. The second batch (`d005-q7` … `d005-p2`) has no results yet.

Your feedback says the warm-up took **60 minutes**. That's four times too long. Today's is smaller (6 questions, 6 cards, 1 prediction) with one-line explanations, and the rule is: **stop at 15 minutes**, even mid-warm-up, and record what you did.

## What went well
- **`fetchServiceState` is correct and honest** (`web/dashboard/lib/readiness.ts`). `new URL("/readyz", baseURL)`, the injected `fetchReadyz`, `AbortSignal.timeout`, `cache: "no-store"`, and a bare `catch` that returns `"unavailable"`. In your refactor you also replaced `stateFromReadyzStatus(500)` (a trick: "pretend it was a 500") with a plain `return "unavailable"`. That's the better version: it says what it means.
- **The doc comments** (`27c345b`). TSDoc with `@param` and `@returns`, and comments that say *why* ("a cached answer could be out of date"), not *what*. "This function does not throw" is exactly the sentence a caller needs.
- **Your fourth test** (`fetch-service-state.test.ts`, "can't be reached"): the right fake (`TypeError("fetch failed")`, what Node's `fetch` really throws), the same shape as the timeout test, named after your scenario.
- **Drill B's edges** (`readiness.test.ts`): `500`, `599` inside; `499`, `600` outside. Boundary value analysis done right, and as a new `test.each` that reads well.
- **You archived both open changes** (`log-rejected-fields-safely`, `show-real-readiness`) and the living specs were updated. That's the "after merging" step, done without a reminder.
- **Your session found a real bug.** "Long string is not validated" is true: `camera_id` has no length limit. That's OWASP API4 (unrestricted resource consumption) territory, and it's today's C challenge.
- **`lab feedback` and the timer:** both used. The plan is now built on your numbers, not guesses.

## Issues

### 1. Docs: the README table contradicts the spec (should fix, 3 min, today)
`web/dashboard/README.md`: the "unknown" row says `no response`, and "unavailable" says only `503`. Your spec (and your code) says the opposite for no response: **no answer at all → unavailable**, and **unknown** is for an answer that isn't a readiness answer (`404`, `301`…). The paragraph above the table also still says "degraded" and "static placeholders". Same lesson as Day 004's arc42 names: *spec, test, code and docs say the same thing.* Today's B-fix.

### 2. Spec: the new scenario's wording (small, today with issue 1)
In `openspec/specs/dashboard-status/spec.md` the GIVEN reads "`ingest-api` answers `GET /readyz` is unresponsive" (two sentences merged), and "unresponsive" sounds like the timeout scenario. The difference between the two is *nobody there* versus *too slow*. Suggested: "GIVEN nothing is listening at `ingest-api`'s address". The `<!-- TODO -->` comment above it is still there, too, in both living specs (`dashboard-status` and `event-ingest`). Today's B-fix.

### 3. The session: what it found, and what it missed
- **Found:** bug #1, long `camera_id`. Good. But it has no issue yet, and its "regression scenario" column says "long string", which isn't a scenario. Today's C turns it into both.
- **Missed:** the 202 answer. Your note "valid request get valid response" is the moment it was in front of you: the body is `{"event_id ": "123"}`, a key with a trailing space and a hard-coded id. Dev's simulator would read `body["event_id"]` and crash. An Antisocial tour mostly sends bad input, but the persona (Dev, reading every answer) is the reason to *read the good answers too*. Today's A fixes it.
- **Notes:** five lines, without what you sent or what you saw. "long string is not validated" should read something like `camera_id` = 10,000 × "a" → 202. Notes are your evidence; next week's sheet should let someone else repeat each try.
- **Debrief (PROOF):** "error all over", "looks good", "100%" don't tell the next tester anything. And **Feelings: 5** with the 202 bug still there is a signal: confidence should come from what you tried, not from who built it. Tests (and mentors) miss things; that's why sessions exist.
- **Variation:** no field *names* tried (Day 004 review, issue 3: log injection), no wrong content type. Fine for a first session; the next one gets a narrower charter.
- **Formatting:** your new Prettier setting (`proseWrap: "always"`) re-wrapped the sheet, so the **Charter**, **Tour** and **Build** lines merged into one paragraph. Use `"proseWrap": "preserve"` (or a blank line between those lines). ADR-0012 chose Oxfmt for TypeScript; if you keep Prettier for Markdown, add a line to ADR-0012 saying so.

### 4. C-fix: the challenge text was moved, not your paragraph (finished for you)
The root `README.md` got Day 002's *challenge description* (Level, Goal, Feature, Serves…), and the paragraph at `challenges/day-002/README.md` line 143 stayed where it was, so `grep -c "applied with" challenges/day-002/README.md` still gave `1`. After three carry-overs, the instruction "move your paragraph" was clearly not specific enough: **that's on me**, not you. It's now done in `lab(day-006): finish the C-fix…`: the paragraph is under "Security" → "How changes land", and Day 002's README points to it. Nothing for you to do; just look at the diff.

### 5. A copy of the session sheet in `answers/day-005/` on `main` (removed)
`answers/day-005/c-explore.md` was an older copy of your session sheet. On `main`, nothing should be under `answers/`: answer sheets live only on the `answers` branch, and `lab answer` reads them from there. It's removed in the same housekeeping commit.

### 6. TDD and commits (lesson, no fix)
No red commit this time: the drill and the challenge each arrived as one commit with tests *and* code. `lab save` at red is what lets the review see that the test failed for the right reason. Also: `added docstring` has no `day-005:` prefix (use `lab save`, which adds it), and the drill commit also bumped the dev container's CLI versions. Version bumps belong in their own commit (or the mentor's upgrade PR), so a review can see each change alone.

**Security checklist** (`security-hardening`): no secrets or personal data in the diff. `fetchServiceState` builds its URL from configuration, not user input, so no SSRF risk yet; when `INGEST_API_URL` arrives, it comes from the environment only. **UX checklist:** the states are honest (DOET feedback): no answer is never shown as healthy. The README table is the only place that tells a different story (issue 1).

## Reference solutions
- **Drill B** (done): yours matches `lab answer drill-b`. The `if (!status)` check is harmless but can't happen: a real `Response` from `fetch` never has status `0` here.
- **B** (done): yours matches `lab answer b`, plus `cache: "no-store"` and the comments. The answer sheet's "Compared with your solution" section is worth reading for the `catch` line.
- **C-explore:** `lab answer c-explore 004`. Compare its notes and debrief with yours: notice each note has *input → result → question*.

## Industry insight
The 202 bug is a classic: the happy-path test checked **only the status code** (`assert response.status_code == 202`), so the body could be anything. In production APIs, teams close this gap two ways: a **response model** (FastAPI validates and documents what the endpoint returns, so a wrong key can't leave the server), and **contract tests** that check the body against the OpenAPI document (Schemathesis, Pact). In a client conversation, "your tests pass, but the client can't read the answer" is how integration bugs reach production. "We test the contract, not just the status code" is a sentence Foci's clients want to hear.

## Pace
From `lab feedback`, the timer (112.9 min) and `pace_report.py --pr 24 --day day-005`:

| Challenge | Expert min | Planned at 6.2 | Reported | Timer | Commits | Actual | Pace factor |
|---|---|---|---|---|---|---|---|
| C-fix | 0.5 | 3 | — | | ≈4 (in the drill commit) | 4 | 8.0 |
| drill B | 1.5 | 9 | — | | ≈24 (03:30–03:58 UTC, with C-fix) | 24 | 16.0 |
| B | 4.5 | 28 | **60** ("i have no idea") | | 58 | 60 | 13.3 |
| C-explore | 18 (time box) | 18 | — | | 22 (04:59–05:21 UTC) | 22 | 1.2 |
| **Day** | 24.5 | 58 | | 112.9 | | 110 | **4.5** |

- **The day factor (4.5) hides the coding pace.** The time-boxed session counts 18 expert minutes and kept to its box (1.2). The coding work (C-fix, drill B, B) took **88 minutes for 6.5 expert minutes: 13.5**. `labdata.py pace` → `plan_with` 6.0, but that would plan too much coding. Day 006 has no time-boxed session, so it's planned with the **coding factor of the last three days: (6.7 + 6.7 + 13.5) / 3 ≈ 9.0**. When there's a session in the day, it's planned at its time box.
- **Why B was slow:** you reported clarity **2** and stuck at **step 2** (the fake passed in). Two new concepts in one challenge, both new in TypeScript, and your energy was low. So today's A introduces both of its new ideas in the **drill** first, one at a time, and the challenge only reuses them.
- **Cycle time:** median 3 minutes between commits, but no commit for 52 minutes during B: that's the "stuck without knowing it" pattern. Rule from "Going faster": open a hint after **10 minutes** stuck, ask the AI tutor after 20.
- **TDD signals:** no test-only commits (issue 6).
- **Friction:** one message without the prefix; a formatter change in the middle of the day (Prettier), which re-wrapped files.
- **Answer sheets opened:** none (`answer_sheets.csv` is empty). Your feedback says hints opened: `50`, which I read as "about half the hints". Fine: hints are there to be used.
- **"Going faster" fix to try next:** the **10-minute rule**. Set a timer on your phone at each step; when it rings and you're still stuck, open the next hint.

## Learning progress
- **Applied without help:** `test.each` (routine), boundary values, a fake that throws, `try`/`catch` as a value, TSDoc comments, `openspec archive`.
- **Needs more practice:** dependency injection in TypeScript (stuck at step 2: comes back on the next B), red commits, keeping docs in step with the spec.
- **Levels:** B stays at **1** (clarity 2 on a done challenge: same size and level next time, more examples). A stays at **2** (next A is today). C goes down to **2** for Python-flavoured C work: the C-fix was partial because the instruction was unclear, and today's C is a small Python regression test.
- The concept ladder in `docs/learning/README.md` is updated.

## Reading notes and interview answer
No new notes in `docs/reading-notes/`, and no written answer to Day 005's interview question. Both optional. A 5-line note on EST ch. 3 ("what I'd vary next time") would sharpen next week's session more than anything else.
