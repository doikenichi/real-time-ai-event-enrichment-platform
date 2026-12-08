# Day 004 — Review

Reviewed on 2026-12-08 (Alberta time) from PR #22 (merged), commits `a59a320` to `c21d153`. Review by the scheduled mentor run, with the `code-review-mentor` skill.

| | Challenge | Status |
|---|---|---|
| drill A | Every label in the spec is accepted | **done** |
| A | Refused fields are logged by name, never by value | **done**, with two small fixes for Day 006 |
| C-explore | First exploratory session: `POST /events`, Antisocial tour | **not started** → Day 005 |
| C-fix | "How changes land" in the root `README.md` | **not started** (third time) → Day 005, first thing |

The Python tests could not be run here (the mentor sandbox has no Python 3.15 and no network for packages), so the code was reviewed by reading it, line by line.

## Warm-up
`warmup_results.csv` is still empty: no results were recorded for any warm-up so far, so spaced repetition can't tell what you know yet, and every topic stays "due". Today's warm-up repeats the due topics from Day 004 (logging without personal data, `caplog`, equivalence partitioning, the Antisocial tour). After it, please run `lab warmup missed … correct rest`, or reply in the chat with the ids you missed: one line is enough.

## What went well
- **Drill A, the test that was missing** (`services/ingest-api/tests/test_events.py`, `test_every_label_in_the_spec_is_accepted`): four labels from the spec, parametrized, asserting the label that came back. Then the `Literal` fix in `events.py`, the regenerated `docs/contracts/schemas/camera-detection.v1.json` (the `enum` now matches the spec), the living spec updated, and the change archived. That's the whole loop, spec → test → code → contract → docs, done without hints.
- **A, the privacy assertion is the strong kind** (`test_events_api.py`, both logging tests): `repr(vars(record))` over **every** record, not `caplog.text`. A value hidden in an extra field can't slip past it.
- **A, your spec refinement** (`openspec/changes/log-rejected-fields-safely/specs/event-ingest/spec.md`): you chose a *different* second field (`vehicle_speed`, a non-identity value) instead of copying the plate. Good variation: the rule is "no refused value", not "no identity value".
- **A, the code** (`app.py`, lines 12 and 84–86): a module logger with `getLogger(__name__)`, a fixed message `detection_rejected`, names only in `extra`, and one record per request, not one per error. Exactly the structured-logging shape.
- **Docs** (`docs/architecture/README.md`, §8.1): rule, why, where, tests. The "logs are copied to places nobody reviews" sentence is the real reason, in your words.
- **TDD evidence:** red (`0534bbe`, tests only) before green (`fe1b356`), then docs. You also archived `accept-camera-detections`, which had been open since Day 003.
- **The Windows dev container fix** (`a0f8dfc`, `10c6532`): you found and fixed a real environment problem (the global CLIs missing from `PATH` after `nvm install`) with a comment that explains *why*. That's how a senior engineer leaves a fix.

## Issues

### 1. Correctness: the log names every invalid field, not only the refused ones (should fix, Day 006)
`app.py`, line 84 takes `loc[-1]` from **every** error. The spec says the log names fields "the schema doesn't define" (`extra_forbidden`). Today a confidence of `1.5` writes `detection_rejected` with `refused_fields: ["confidence"]`: a field that *is* in the schema, reported as refused. A missing `camera_id` would be listed as "refused" too, and a body that isn't JSON gives a number (a character position) as a field name.
The guide said "the names of `extra_forbidden` errors", and both tests only send unknown fields, so they stay green. It's the Day 003 lesson in a new place: **test both sides of the rule**. A test that sends a bad confidence and asserts *no* `detection_rejected` record would have caught it.
**Fix (Day 006, A, test-first):** filter on `error["type"] == "extra_forbidden"`. The reference solution is on the answers branch: `lab answer a 004` (section "Compared with your solution").

### 2. Docs: §8.1 names tests that don't exist (quick fix)
`docs/architecture/README.md` §8.1 lists `test_refused_fields_are_logged_by_name` and `test_refused_field_values_are_not_logged`. The real names are `test_an_identity_attribute_is_logged_without_its_value` and `test_two_unknown_fields_are_named_in_one_log_record`. Docs that point at the code must use the real names, or the next reader searches for nothing. Folded into Day 006's A.

### 3. Security: a refused field's *name* is client input too (think about it; no change yet)
`refused_fields` holds names the client chose. A client can send a key that is 10,000 characters long, contains a line break, or *is* a value (`{"0.12,0.98,0.33": 1}`). OWASP's Logging Cheat Sheet calls this **log injection**: log readers and alert rules can be fooled by attacker-shaped text. The usual guards are a JSON log format (Phase 4; it escapes line breaks), a cap on the length and number of names, and, for identity data, logging a count instead of names. Worth a try in your exploratory session (variation: field *names*, not just values). Not a bug in the spec yet; it becomes one if the session shows a problem.

### 4. TDD: the red test asserted something contradictory (lesson, no fix)
In `0534bbe`, the two-fields test asserted `len(logs) == 2` and then `refused_fields == ["face_embedding"]` **and** `== ["vehicle_speed"]` on the same record: it could never pass. You corrected it in the green commit (`fe1b356`). Fine this time, but changing a test in the green step hides whether the code or the test changed. Tip: before `lab save` on red, read the failure and ask "is this the failure the scenario predicts?" The guide predicted `assert 0 == 1`; yours failed on that line too, so the rest of the test was never read.

### 5. Process: one big line-ending commit (fixed by the mentor)
`a0f8dfc` rewrote 47 files with Windows line endings (CRLF): every line showed as changed, which hides real changes in review. Then the union merge on `.lab/data/*.csv` treated each CRLF line as new and kept both copies: `pace.csv` and `warmup_items.csv` got a second header and repeated rows, `lab data` failed validation, and `labdata.py pace` crashed. **Fixed today:** `.gitattributes` now has `* text=auto eol=lf`, every file is stored with LF again (a line-endings-only commit), and the lab data reader reads a doubled table once, without removing any row (the tables stay append-only). Nothing for you to do, except `git add --renormalize .` once if `git status` shows files you didn't touch after `lab pull`.

### 6. Not started: the exploratory session and the C-fix
Both are first on Day 005. The C-fix has now slipped three times. It's 3 minutes, so it goes first, before the timer-heavy work.

**Security checklist** (`security-hardening`): no secrets or personal data in the diff; the only new input path is logging, which keeps values out (issue 3 is about names). **UX checklist:** no UI change.

## Reference solutions
- **Drill A** (done): matches the answer sheet; one idiomatic alternative is to read the labels from the type itself, `typing.get_args(CameraDetection.model_fields["label"].annotation)`, so the test can't drift from the code. But that would test the code against itself. Your version tests the code against the **spec**, which is the point of this drill. Keep yours.
- **A** (done): `lab answer a 004`. The reference filters `extra_forbidden`, builds the list once, and logs only when it's not empty. A line-by-line comparison with your handler is in its "Compared with your solution" section.
- **C-explore** (not started): `lab answer c-explore 004`, only **after** your debrief.

## Industry insight
In production, "log the names, never the values" usually lives **in the logging pipeline**, not in each handler: structlog processors or an OpenTelemetry Collector `redaction` / `transform` processor drop or hash attributes not on an allow-list, so a new handler can't leak by mistake. Your test is still needed: it's the contract the pipeline must keep. In a client conversation (Foci builds for public-sector clients), the question is usually "can you show us personal data never reaches the logs?". A test that fails the build when a known identity value appears in any captured log record is a concrete, auditable answer, much stronger than a policy document.

## Pace
No `lab feedback` rows and no timer sessions for Day 004, so the minutes come from commit times only (a lower bound: work before the first commit isn't counted).

| Challenge | Expert min | Planned at 5.6 | Reported | Timer | Commits | Pace factor |
|---|---|---|---|---|---|---|
| drill A | 2 | 11 | — | — | 7 (04:45–04:52 UTC) | 3.5 |
| A | 5 | 28 | — | — | 40 (04:52–05:32 UTC) | 8.0 |
| C-explore | 18 (time-boxed) | 18 | — | — | — | carried over |
| C-fix | 0.5 | 3 | — | — | — | carried over |

- **Day pace factor:** 6.7 (47 commit minutes for 7 expert minutes). `labdata.py pace` → `plan_with` **6.2** (days 2–4: 5.2, 6.7, 6.7). Day 005 is planned at 6.2: 58 minutes.
- **Cycle time:** one session, 6 learner commits, median 9 minutes between commits (`pace_report.py`). Drill A was fast (3.5): the review concepts are becoming routine.
- **TDD signals:** red before green for both; the red test needed a fix during green (issue 4).
- **Friction:** one commit message without the `day-004:` prefix (`devcontainer`); the Windows line-endings detour before the drill.
- **Answer sheets opened:** none.
- **"Going faster" fix to try next:** use the **timer and `lab feedback`**. Without them the plan can only guess from commits. `lab start 005` after the warm-up, `lab feedback` when you stop.

## Learning progress
- **Applied without help:** `pytest.mark.parametrize` (third time, routine soon), testing both sides of a list (drill A), `caplog` with a strong assertion, a module logger with `extra`.
- **Needs more practice:** testing both sides of a *rule inside the handler* (issue 1: which errors get logged); reading the red failure before committing it (issue 4).
- **Levels:** A moves up to **2** (supported): two done challenges in a row, Day 003 and Day 004, both with no hints. Day 006's A gives numbered steps with a goal, a check and hints, and examples only for ideas you meet for the first time. B stays at 1 (next B turn is today). C stays at 3.
- The concept ladder in `docs/learning/README.md` is updated.

## Reading notes and interview answer
No new notes in `docs/reading-notes/`, and no written answer to Day 004's interview question. Both are optional; a 5-line note on EST ch. 4 after your session would make the warm-up's book half much better.
