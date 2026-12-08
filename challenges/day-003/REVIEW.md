# Day 003 review

Reviewed on 2026-12-02 (Alberta time) from PR #17, **rebase-merged** into `main` (11 of your commits, `b606faf` … `d6ebaa3`). What was checked and how:
- **A:** reviewed by reading the diff and the commit order. FastAPI and Pydantic can't be installed in the mentor sandbox this run (no network for packages), so **no test was run here**. Run `lab test a` to confirm: it should say **20 passed**.
- **C-fix:** checked in `main` with `grep`.
- **Pace:** `lab feedback` rows in `.lab/data/feedback.csv`, the timer in `sessions.csv`, and `python3 scripts/pace_report.py --pr 17 --day day-003`.

| Challenge | Status | In one line |
|---|---|---|
| Drill A: make the green tests prove the rules | **partial** | the time-zone test is now red-then-green for the right reason (well done). But `label` lists the wrong four words, so a `vehicle` detection is refused. It's today's drill A. |
| A: `POST /events` | **done** | the route, the one handler, the pointers, your own "two unknown fields" test, the `problem()` builder and the contract are all in. Two small fixes, and one for your exploratory session to find. |
| C-fix: "How changes land" | **not in `main`** | you reported it done in 5 minutes, but the root `README.md` has no `### How changes land`, and the paragraph is still in `challenges/day-002/README.md`. It probably never got a `lab save`. 3 minutes today. |

You did drill A and challenge A in one evening, opened no hints and no answer sheets, and every TDD step has its own commit. That's the best day so far.

---

## Drill A: the tests prove the rules

### What went well
- **The time-zone test is fixed for real.** `services/ingest-api/tests/test_events.py:54-59` sends the right key (`"observed_at"`, no space) and asserts the **reason** (`timezone_aware`), not just "some error". The red commit (`b606faf`) comes before the fix (`fbc10cf`, `AwareDatetime`). That's exactly the "was it ever red?" habit from the Day 002 review.
- **`ConfigDict(extra="forbid", frozen=True)`** (`events.py:8`), the documented form, from the review.
- **`parametrize` over three bad labels**, including the sneaky ones (`"Person"` with a capital P, and `""`).
- Both scenarios are in the spec, and you archived `add-camera-detection-event`, so `openspec/specs/event-schema/spec.md` is now a living spec.

### Issues
1. **Correctness (must-fix): `label` accepts the wrong four words.** `services/ingest-api/src/ingest_api/events.py:12` says `Literal["ready", "unavailable", "unknown", "person"]`. Those are the dashboard's *service states* from Day 002 B, not camera labels. So `vehicle`, `animal` and `package` are refused with `422`, and `"ready"` is accepted as a detection. The commit message says "labels are person, vehicle, animal or package", the spec says so too, but the code doesn't.
   - **Why no test caught it:** every label test sends a word that must be **refused**. No test sends the words that must be **accepted**, except `person` (in `VALID_DETECTION`). A list of rules needs tests on both sides of the line.
   - **This is partly my instruction error.** Drill A's step 6 said "the four labels from the spec", and in the same sentence showed your TypeScript union `"ready" | "unavailable" | "unknown"` as the "twin". Putting the wrong words right next to the instruction invited the copy. From now on, a guide never shows example values next to the place where different values go.
   - The JSON Schema (`docs/contracts/schemas/camera-detection.v1.json:13-18`) was regenerated from the model, so the contract now publishes the wrong list to every consumer too.
   → **Today's drill A**: a test for every accepted label first (red for 3 of them), then the fix.
2. **Spec, small:** the "two unknown fields" scenario in `openspec/changes/accept-camera-detections/specs/event-ingest/spec.md` is right, but the TODO comment above it is still there. Delete a TODO once it's done, so the next reader isn't sent to do it again.

---

## A: `POST /events`

### What went well
- **The handler is right, and short.** `app.py:77-91`: one `@app.exception_handler(RequestValidationError)`, the pointer built from `loc[1:]` with `str(part)` (so list positions work too), and `reason` from the error's `type`. Neither `input` nor `msg` is ever copied. That's the privacy rule (ADR-0007) met in one place, for every route.
- **Your own test is stronger than the one I asked for.** `test_two_unknown_fields_are_both_named` (`test_events_api.py:93-110`) checks the status, the content type, both pointers in order, **and** that neither value leaks. You used a value nobody would guess (`"wild rose county"`), which makes the `not in` check meaningful.
- **Red first, then green:** `9776345` (5 failing tests) → `ce12287` (route) → `58b1090` (handler and refactor). The commit messages read like the spec.
- **You took the review's advice:** `problem(status, title, **extra)` (`app.py:14-25`) builds a **new** response every time, and `/readyz` uses it for both 503s. The shared `ERROR_RESPONSE` object is gone.
- **The contract is in:** `docs/contracts/openapi.yaml` has `POST /events` with the `$ref` to the JSON Schema, a `202`, and a `422` with `application/problem+json` and `ValidationProblem`. You said this part was hard. It's correct.

### Issues
1. **The `202` answer (should-fix).** Look at what `event_create` returns (`app.py:68-75`). I'll leave this one for **today's exploratory session**: send a valid detection and read the `202` body slowly, character by character. Two things are wrong with it. Your session sheet is where you'll write them down.
2. **Problem details without a `detail`.** RFC 9457 makes `detail` optional, so this isn't wrong. But one short human sentence ("The detection is not valid; see `errors`.") helps the camera developer who reads the answer in a terminal at 2 a.m. Optional.
3. **Still open from Day 002: problem details only for errors.** The `/readyz` success (`app.py:55-63`) still answers `{"type": "about:blank", "title": "success", "status": 200}`. Those are error fields. `{"status": "ready"}` is enough. It's in `skills_to_reinforce`; a 2-minute stretch today.
4. **Docstrings, tiny:** `problem()` says "Creates JSONResponse for error responses". Python's convention (PEP 257) is the imperative mood: "Build an RFC 9457 problem-details response." Your other docstrings already do it ("Report whether…").

### Reference solutions
- **Drill A, the labels:** after you've done today's drill, `lab answer drill-a 004` explains the fix line by line. In short: the `Literal` lists exactly the four words in the spec, and a parametrized test over those four words proves each one is accepted.
- **C-fix:** the root `README.md`, right after the first paragraph of `## Security`:
  ```markdown
  ### How changes land
  Changes land on `main` only through pull requests merged with **Rebase and merge**. …
  ```
  with your Day 002 paragraph as the body (it's good; it only lives in the wrong file). Then remove it from `challenges/day-002/README.md`. Line by line: `lab answer c-fix 003`.
- **Your Day 003 solution compared with the answer sheet** (`lab answer a 003`): the same handler, almost to the character. Two differences: the sheet's route returns the real `event_id` from the validated detection (see issue 1), and it adds a `detail`. Your `problem()` matches the sheet's.

---

## Industry insight
**Testing an allow-list means testing both sides of the line.** Your label test proves that three bad words are refused, and it would still pass if the list were empty except for `person`. In QA this is **equivalence partitioning**: the inputs split into classes (every allowed label, every disallowed word), and you need a test from *each* class, including each *allowed* value when the list is short. Production teams do it in three ways:
1. **One parametrized test per side**: "every allowed label is accepted" and "these unknown labels are refused". Today's drill.
2. **One source of truth**: the spec, the model and the JSON Schema should come from the same list. Later, the TypeScript gateway will read the JSON Schema, so a wrong `enum` would break *two* services. Contract tests (Phase 1) compare the producer's schema with what consumers expect.
3. **Property-based testing** (Hypothesis in Python, fast-check in TypeScript) generates many inputs automatically and finds the edge you didn't think of.

In a client conversation: "the tests were green, but they only tested what should fail" is one of the most common reasons a release breaks a happy path, and it's the first thing a senior QA checks in a review.

## Pace
Sources: your `lab feedback` rows for day 3 (A 75 min, C-fix 5 min, warm-up 80 min), the timer (one session, 155 min), and `scripts/pace_report.py --pr 17 --day day-003`.

| Challenge | Planned at your pace | Expert estimate | Reported | Timer | Measured from commits | Pace factor vs expert |
|---|---|---|---|---|---|---|
| Drill A + A | 55 min | 11 min | **75 min** | 155 min (includes ≈ 80 min of warm-up) | 83 min | **6.8** |
| C-fix | 5 min | 1 min | 5 min | | no commit | **5.0** |
| Day | 60 min | 12 min | **80 min** | | 94 min active | **6.7** |

- **The warm-up took 80 minutes.** It's meant to take 10–15. You said the quiz and flashcards were excellent but the answers were too long, so today's warm-up has fewer items (6 + 6 + 1) and one-line explanations. If it runs over 15 minutes again, stop and record what you did: the rest comes back another day.
- **Start the timer *after* the warm-up.** This time the timer included it, so 155 timer minutes is really about 75 of lab work. `lab start 004` after the warm-up, before the drill.
- **Planning factor:** the last three days are 4.9, 5.2 and 6.7, so `python3 scripts/labdata.py pace` → **plan with 5.6**. 60 minutes at your pace is about 11 expert minutes. Today: drill A (≈ 11 min), A (≈ 28 min), the first exploratory session (time-boxed at 18 min, which doesn't scale with pace), and the 3-minute C-fix.
- **Clarity 3 on A** (you said the handler explanation needed simpler words and a smaller example, and the OpenAPI step needed a worked example). Today's A keeps the same size and level, every step has a tiny example first, and the docs step has a worked example on a different topic.
- **TDD signals:** 1 test-only red commit for the drill, 1 for A (5 failing tests), 2 code commits without tests (the docs and the refactor: expected). **Friction:** 1 message without the `day-003:` prefix (`feedback`), and edits to challenge files (FEEDBACK and the session log: expected). **Median 5.2 minutes between commits**, down from Day 002: that's `lab watch` doing its job.
- **Answer sheets opened:** none. **Hints opened:** none reported.
- **Instruction errors fixed:** (1) drill A put the wrong example values next to the instruction (see drill A, issue 1); the guide format now forbids it. (2) The handler and OpenAPI steps lacked a small worked example; today's guide has one per step.
- **"Going faster" fix to try next:** run `lab save` right after each check passes (the C-fix was done but never saved), and `lab start` *after* the warm-up.

## Learning progress
- **Applied without help:** asserting the reason (`timezone_aware`, `literal_error`), a red commit before each green, a refactor to a builder function from the review, and `parametrize` with edge cases (capital letter, empty string).
- **Needs more practice:** testing both sides of a rule (allowed *and* refused), "spec, test and code say the same thing" (the labels again), problem details only for errors (`/readyz` 200), and saving every finished step.
- **Levels:** A stays at **1**: the drill is partial, partly because of my instruction. It moves to 2 after two done challenges in a row with few hints, so a clean Day 004 counts as the first. B stays at **1** and C at **3** (no new B or C work).
- **Concept ladder** (`docs/learning/README.md`): the POST route and the exception handler move to *practising* (applied, no hints); `pytest.mark.parametrize` and Pydantic `Literal` stay *practising*; "test both sides of the line" is added.

## Interview drill
No answer was written for Day 003 (the section in `docs/interview/README.md` still says *Your answer here*). That's fine: the question is a good warm-up for today's insight. When you answer it, use the labels as your second piece of evidence: a test can be green for the right reason and still miss half the rule.

**Evidence table:** "refused fields are named in problem details without their values" is now built (`test_events_api.py`, Day 003), so I've added it to the table in `docs/interview/README.md`.

## Reading notes
No new notes in `docs/reading-notes/`. Your reading for this week is in today's README (book references for A and the exploratory session).
