# Day 008 review — Tests that can fail

| | Challenge | Status |
|---|---|---|
| B-fix | The address test names the spec's value | **done**, two small leftovers (issues 1 and 2, today's B-fix) |
| drill A | `refused_field_names`: a list comprehension with a filter | **done**, red commit first |
| A | The rejection log names only unknown fields; arc42 §8.1 | **done**, red commit first; the arc42 step was done by an AI helper |

Everything was run on this run's sandbox (Python 3.15.0b4, Node.js 22.23, since Node 26 couldn't be downloaded here): `pytest` → **41 passed**, `ruff check` and `ruff format --check` clean, `mypy --strict services/ingest-api/src` clean, `vitest` → **28 passed**, `check-arc42.sh` → only ok, `openspec validate log-only-unknown-fields --strict` → valid. Both changes are now archived (`openspec/changes/archive/2026-12-18-*`), and the living specs carry their requirements.

## Warm-up
`warmup_results.csv` has no rows for Day 007 or Day 008, so the plan can't tell which topics stuck. Your feedback says the Day 008 warm-up took **60 minutes**: four times the limit, again. Today's is smaller (6 questions, 6 cards, 1 prediction, one-line explanations). The rule stays: **stop at 15 minutes**, then `lab warmup missed … correct rest` for what you did, even if it's half.

## What went well
- **Red first, both times.** `8c91c22` (drill tests) and `03584a6` ("failing test: an invalid value writes no rejection log") came before the code. That's the habit the last three reviews asked for, now routine.
- **Your spec refinement is exact** (`openspec/changes/archive/2026-12-18-log-only-unknown-fields/specs/event-ingest/spec.md`, last scenario). You added `vehicle_speed` to the GIVEN, so the scenario has *two* unknown fields around one invalid value, and wrote the AND line as a negative: "no log record names `confidence` as refused". That's what the scenario was for.
- **`refused_field_names` is clean** (`services/ingest-api/src/ingest_api/rejections.py`): a named constant `UNKNOWN_FIELD` instead of a bare string, typed `Sequence[Mapping[str, Any]]` (the function only reads, so it asks for the loosest types), a docstring that says *what* comes back and in *which order*. It never touches `input`, so ADR-0007 holds by construction.
- **The handler test checks every attribute for the values** (`test_only_the_unknown_fields_are_named`, `repr(vars(record))`), with a comment saying why `caplog.text` isn't enough. That's the privacy rule tested where it can actually fail.
- **B-fix:** the test now names `http://localhost:8000` written out, and `test.each` shows the value with `%j`. The tautological test is gone.

## Issues

### 1. B-fix: a second setting for the same address (should fix, today's B-fix)
`web/dashboard/lib/service-address.ts`, line 1: `process.env.LOCAL_INGEST_API || "http://localhost:8000"`. The guide asked for a fixed default that "reads no environment variable of its own". Now there are two settings for one address, and only `INGEST_API_URL` is in the spec and the README. Someone who sets `LOCAL_INGEST_API` by accident (it reads like a sensible name) silently changes where the page looks. One setting, one place: the twelve-factor rule from Day 007.

### 2. Docs: the README still says the default shows "Unavailable" (should fix, today's B-fix)
`web/dashboard/README.md`: "falls back to `http://localhost:8000`, so the service will show as "Unavailable"". That was true when the default was `""`. Now the default is where `ingest-api` runs locally, so with it running, the page shows **Healthy**. The sentence's first half was updated and the second half kept: the same drift as Day 005's README table. Habit to build: after changing a value, read the whole paragraph around it.

### 3. TDD: the first green step changed the condition, not the list (lesson, no fix)
`15bccda` made the test pass with `if field_errors and refused_field_names(exc.errors()) != []:` while still logging `field_errors`, every field. Green, but the log still named `confidence` whenever an unknown field came with it. Your next test (`test_only_the_unknown_fields_are_named`) caught it, and `929d4b4` fixed it properly. That's TDD working: the second test exposed a too-clever first green. Your feedback names this as the hard part ("connecting the pieces"). The idea to keep: **the helper replaces the old list; it doesn't sit next to it.** When you add a helper, look for the line it makes unnecessary, and delete it.

### 4. The arc42 step and the feedback were written by an AI helper (lesson, no fix)
Your feedback row says "the arc42 docs step I did for you", written to you. Using an AI helper is fine, and the §8.1 text is accurate. But the docs step is where *you* check that spec, tests and docs agree, and that's how issue 2 would have been caught. Next time, ask the helper to *explain* (or to review what you wrote), and write the 2–3 lines yourself. And in `lab feedback`, write in your own words what the helper did: the plan is sized from those rows.

### 5. Small things (no fix needed)
- `error["loc"][1]` is right for a JSON body (`("body", "face_embedding")`). `error["loc"][-1]` reads "the last part" and stays right if fields are ever nested (`("body", "meta", "face_embedding")`). Worth knowing; not worth changing today.
- `tests/test_contract.py` makes `mypy --strict` on the tests complain about missing PyYAML stubs. That's my test file from Day 007, not yours; `lab check a` only type-checks `src`, so it doesn't block you. Tracked for the next A.
- `"a blank  (%j) configured address…"` has a double space. Cosmetic.

**Security checklist** (`security-hardening`): no secrets or personal data in the diff. The log names only fields the schema doesn't define, read from `loc`; no value from `input` is read. The second environment variable (issue 1) is configuration, not user input, so it isn't an injection risk, but every undocumented setting is attack surface someone forgets to review. **UX checklist:** not a UI change today; today's session looks at the page with Norman's eyes.

## Reference solutions
All three are done; compare with the answer sheets:
- **B-fix:** `lab answer b-fix 008`. Yours matches, except that line 1 keeps `process.env.LOCAL_INGEST_API ||` (issue 1).
- **Drill A:** `lab answer drill-a 008`. Yours matches, except `loc[1]` where the sheet has `str(error["loc"][-1])` (issue 5; the `str` matters because a location part can be a number, such as a list index).
- **A:** `lab answer a 008`. Yours matches the final version. Its "common mistakes" doesn't list issue 3 (keeping the old list next to the helper); it's added there today.

## Industry insight
Issue 3 is the most common integration bug in code review: a new helper is added, its unit tests pass, and the caller keeps using the old value next to it. Tests at two levels caught it here: the helper's unit tests (drill A) proved the function, and the handler test proved the wiring. In consulting terms, that's the **test pyramid** paying for itself: "our unit tests pass" says the parts are right; only a test through the real entry point (here `POST /events`) says they're connected. Foci's posting asks for automated testing at several levels; this is the story to tell.

## Pace
From `lab feedback`, the commits (`pace_report.py --pr 31 --day day-008`) and no timer (`lab start` wasn't used, so the timer has 0 minutes):

| Challenge | Expert min | Planned at 16 | Reported | Commits | Actual | Pace factor |
|---|---|---|---|---|---|---|
| B-fix | 1 | 8 | — | 17 (03:55–04:12 UTC) | 17 | 17.0 |
| drill A | 1 | 8 | 35 (share of 120) | 20 | 35 | 35.0 |
| A | 2 | 12 | 85 (share of 120) | 48 | 85 | 42.5 |
| **Day** | 4 | 28 | | 90.6 active | **137** | **34.2** |

- **My expert estimates were too small** (0.5, 0.5, 0.75 minutes); the factors above use re-estimated ones (1, 1, 2), recorded as newer rows in `.lab/data/pace.csv`. `labdata.py pace` → **plan_with 25.6** (days 006–008).
- **Day 008 took about 137 minutes** for a 28-minute plan, plus a 60-minute warm-up. That's too much for a 30-minute target, so today has no new code concept: a time-boxed session (it can't overrun if you stop at 20) and an 8-minute fix.
- **Cycle time:** median 6.7 minutes between commits; one session of 76 minutes. The longest gap was during A's wiring (issue 3).
- **TDD signals:** 3 test-only commits (red steps), 3 code commits without tests (the green steps): exactly the pattern wanted.
- **Friction:** none in the checks; difficulty 3, clarity **2**, wishes "unclear". The guide's step from "the helper works" to "the handler uses it" was too big a jump; next time a step like that gets its own check.
- **Answer sheets opened:** none recorded; "hints: 2".
- **"Going faster" fix to try next:** **`lab start 009`** before the first step. Days 006, 007 and 008 have no timer, so every pace number above is a guess from commits.

## Learning progress
- **Applied without help:** red commits (third day in a row), test both sides of a rule, `caplog` with a negative assertion, a spec scenario refinement.
- **Needs more practice:** wiring a new helper into its caller (issue 3); keeping docs in step after a change (issue 2, the third time).
- **Levels:** A stays at **2** (done, but clarity 2 and the wiring was hard: one more guided A). B stays at **1**. C stays at **2**; today's session is C.
- The concept ladder in `docs/learning/README.md` is updated.

## Reading notes and interview answer
No new notes in `docs/reading-notes/`, and no written answer to Day 008's interview question. Both optional. Today's reflection prompt (in the Day 009 README) is a 3-line note: a good first one.
