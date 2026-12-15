# Day 006 — Review so far (the day is still open)

Reviewed on 2026-12-15 (Alberta time) from PR #27 (open), commits `ddc8c53` and `8e536f9`. Review by the scheduled mentor run, with the `code-review-mentor` skill. It will be completed when A and C are in.

| | Challenge | Status |
|---|---|---|
| B-fix | The dashboard README and specs say what the code does | **partial**: the specs are right, two things in the README aren't (issue 1, ≈2 min) |
| drill A | `EventAccepted`, the 202 answer as a type | **done** |
| A | The route returns it | not started: **next** (≈27 min) |
| C | Your session's bug #1 becomes an issue and a regression test | not started (≈14 min) |

**Checked by running:** your `test_event_accepted.py` and `test_events.py` pass here (16 passed, Pydantic 2.13 and pytest 9.1 on Python 3.13). With `extra="forbid"` removed from `EventAccepted`, your second test fails with `DID NOT RAISE`, so it really guards the rule. Not run here: FastAPI tests, ruff, mypy and `openspec` (no package network).

## Warm-up
No results recorded for the Day 006 warm-ups yet. `lab warmup missed q3 correct rest` takes ten seconds. Without results, the same topics keep coming back.

## What went well
- **The drill is right at the first commit.** `EventAccepted` (`services/ingest-api/src/ingest_api/events.py`) uses `UUID`, like `CameraDetection.event_id`, so the route can pass the id straight through. It matches the answer sheet, and you didn't open it.
- **Your test asserts the reason** (`errors()[0]["type"] == "extra_forbidden"`), not only that *something* failed. An invalid id would raise a `ValidationError` too; only the reason tells them apart. The drill named the reason; the test around it is yours, in the same shape as Day 002's.
- **The spec scenario is now precise:** "nothing is listening at ingest-api's address" (`openspec/specs/dashboard-status/spec.md`). *Nobody there* and *too slow* are two different tests, and now they read that way.
- **You replaced four "TBD" Purpose paragraphs** nobody asked you to fix. A living spec that says *why* it exists is worth reading. One detail for the next B: the dashboard's Purpose says it "polls" every service. It will ask once per page load, and only after Day 007's B.

## Issues

### 1. Docs: the README table still disagrees with the spec (finish it first, ≈2 min)
In `web/dashboard/README.md`:
- **The table:** "no response → unavailable" is fixed. But `503` is now listed under **unknown**, and the spec says *a server error (`500`–`599`) means unavailable*. `stateFromReadyzStatus` and your own boundary tests agree with the spec. This one matters: `503` is exactly what `ingest-api` answers when it isn't ready, the most common bad case.
- **The sentence above it:** it says the real data "arrives in Phase 1" *and* that the states "are fetched live". The page still shows the fixed `"unknown"` from `lib/services.ts`; `fetchServiceState` exists, but nothing calls it until Day 007.

The exact steps are at the top of the [README](README.md). A way to check a table like this: take each row and ask *which test proves it?* If no test does, the row is a guess.

### 2. My instruction error: the check asked for more than the steps (fixed)
The B-fix told you to delete **two** `TODO` comments, but its "done when" wanted **zero** in every spec, and there were **five**. So the check could never pass. All five scenarios were already written, so I removed the comments in this commit, and the check is now true. Nothing for you to do.

### 3. TDD: no commit at red (lesson, second day in a row)
The drill arrived as one commit, with tests and code together. The red step is the only proof that the test *can* fail. I was able to check it by breaking your code; a reviewer normally can't. `setup.sh` now prints the exact `lab save "failing test…"` line after each red step, so you can copy it.

### 4. Small
- The finished `# TODO (drill A, step 3)` comment is still above your test in `test_event_accepted.py`. Delete a TODO in the commit that does it.
- The B-fix commit has many lines that only re-wrap text (Prettier, `proseWrap: "always"`), which hides the lines you changed. Setting `proseWrap` to `"preserve"` in `.prettierrc` fixes that.

**Security checklist:** no secrets or personal data in the diff. `extra="forbid"` on an *answer* is a good default: an internal field can't leave by accident.

## Reference solutions
- **Drill A** (done): `lab answer drill-a`. The only difference is a one-line docstring, "The 202 answer: which detection was accepted."
- **B-fix:** the spec is the answer; see issue 1.
- **A and C:** after you've tried them.

## Industry insight
A wrong table in a README is how an on-call person loses twenty minutes: the page says "Unknown", the README says "that's a 503", and both are wrong in different ways. Teams avoid it by keeping **one source of truth** (the spec or the OpenAPI file) and either generating the docs from it or linking to it. In an interview: "I treat documentation as something that can fail a review, like code."

## Pace (so far)
| Challenge | Expert min | Planned at 9.0 | Reported | Timer | Commits | Pace factor |
|---|---|---|---|---|---|---|
| B-fix | 0.5 | 4 | — | — | unknown (first commit of the session) | recorded when it's finished |
| drill A | 1 | 9 | — | — | 16 (05:39–05:55 UTC) | 16.0 |

- The 16 minutes is an upper bound: it's the time between two commits and may include a break. **The timer wasn't started**, so I can't tell. `lab start 006` next time.
- Too little data to change the plan. A and C keep their estimates: 2 + 27 + 14 = **43 minutes left**.
- **Answer sheets opened:** none.
- **"Going faster" fix to try next:** `lab start 006` first, then `lab save` at red. Together they show where the minutes go.

## Learning progress
- **Applied with no hints reported or answer sheets opened:** a Pydantic model with `extra="forbid"`, asserting the reason, the other side of a rule.
- **Seen once:** `model_dump(mode="json")`. Challenge A uses the same idea through the response model.
- **Needs more practice:** red commits, docs in step with the spec.
- **Levels:** unchanged until the day is complete (A 2, B 1, C 2).
