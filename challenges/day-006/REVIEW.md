# Day 006 — Review

Reviewed on 2026-12-16 (Alberta time) from PR #27 (merged), your commits `ddc8c53` to `a823444`. Review by the scheduled mentor run, with the `code-review-mentor` skill.

| | Challenge | Status |
|---|---|---|
| B-fix | The dashboard README and specs say what the code does | **done** |
| drill A | `EventAccepted`, the 202 answer as a type | **done** |
| A | The route returns it | **done**, with one contract slip (issue 1 → Day 008 A-fix) |
| C | Your session's bug #1 becomes an issue and a regression test | **done** |

**Checked by running everything, for the first time:** the package registries were reachable today, so this ran on Python 3.15 (beta 4, the build available here) and Node.js 26.15. `pytest` 34 passed, Vitest 22 passed, `ruff`, `mypy --strict`, `tsc` and Oxlint clean, and all 14 OpenSpec items valid.

## Warm-up
All recorded, thank you. One missed of 52: **q3**, why `caplog` can be empty although the code logs (the logger's level filters the record out before `caplog` sees it). The same topic came back in q13 and you had it right.

## What went well
- **You caught a test that couldn't fail.** In `e62c71a` the assertion sat *inside* the `with pytest.raises(...)` block, after the line that raises, so Python never reached it. One minute later (`7e63365`) you moved it out. That is the best moment of the day: nothing was red, and you noticed anyway. Because of that move, the wrong reason you had guessed (`not_a_string`) could show up, and you corrected it to `string_too_short`.
- **Red commits are back.** `596f9b7` (A) and `e62c71a` (C) are tests only. I can see the failure existed before the fix.
- **The route is three lines** (`services/ingest-api/src/ingest_api/app.py`): the id comes from the validated detection, and the return type is the contract. It's the idiomatic FastAPI answer.
- **Your second-id test** sends both detections and checks both whole bodies. A hard-coded id can't pass it.
- **Issue #28 is a good defect report:** steps, expected, actual, why it matters, where it was found. A developer could start from it without asking you anything.
- **The README table now matches the spec**, `503` included, and it says plainly that the page still shows a fixed value.

## Issues

### 1. Contract: the 202 schema landed under 422 (A-fix on Day 008, ≈3 min)
In `docs/contracts/openapi.yaml`, `/events`:
- `"202"` still has no body schema
- `"422"` now points to `EventAccepted`; it used to point, correctly, to `ValidationProblem`

A client generated from this file would expect an `event_id` inside an error, and nothing in a success. The code is right; only the contract is wrong.

**This is mostly my instruction's fault.** The check I gave you was "does the YAML parse?", and it does. A check that can't fail for this mistake isn't a check. Day 008's A-fix gives you a real one: a **contract test**, red first.

### 2. Commit messages: one says "failing test" but holds the fix
`b77ef58` is titled *"failing regression test…"*, but it changes `events.py`: it's the green step. The test's last correction then travelled in `a823444`, *"contract: camera id length"*. Someone running `git log` to find the fix would skip both. Tip: before `lab save`, finish the sentence "this commit makes…".

### 3. Small
- The finished `# TODO` comment is still above your test in `services/ingest-api/tests/test_events.py`. Delete it when you next open the file.
- You added `pyyaml` to the **root** `pyproject.toml`, because my check needed it. It's only used by tests, so I moved it to `ingest-api`'s `dev` group, where Day 008's contract test uses it.
- `lab check b` promised to fix formatting and didn't: my bug, fixed. It now runs Oxfmt, and I formatted the four files it found.
- I archived `return-the-accepted-event-id` and `limit-camera-id-length` for you. **Issue #28 is still open:** close it with a link to PR #27.

**Security checklist:** no secrets or personal data in the diff. `camera_id` is now bounded (OWASP API4), which closes the session's finding.

## Reference solutions
Everything is done, so only comparisons: `lab answer a 006` and `lab answer c 006`. Two differences worth a look:
- The sheet's test sends **one** second detection; yours sends both. Yours proves more and is longer. Both are fine.
- `parametrize("length, error_code", ...)` and `parametrize(("length", "error_code"), ...)` do the same. Ruff's optional pytest rules prefer the tuple.

## Industry insight
Issue 1 is called **contract drift**: the published API description and the real API slowly disagree. Teams stop it in CI. Some generate the OpenAPI file from the code and fail the build when the committed copy differs; others write the contract first and test the running service against it, with tools such as Schemathesis. In an interview: *"Our contract said 422 returns a success body. Every unit test was green, because none of them read the contract. So I added a test that does."*

## Pace
| Challenge | Expert min | Planned (at 9.0) | Reported | Timer | Commits | Pace factor |
|---|---|---|---|---|---|---|
| B-fix | 0.5 | 4 | — | — | 5 | 10.0 |
| drill A | 1 | 9 | — | — | 16 | 16.0 |
| A | 3 | 27 | — | — | 40 | 13.3 |
| C | 1.5 | 14 | — | — | 26 | 17.3 |
| **Day** | **6** | **54** | — | — | **87** | **14.5** |

- **Every minute here is a guess from commit times.** There is no timer session and no feedback for Day 006, so breaks may be counted as work. Two commands fix that: `lab start 007` before, `lab feedback` after.
- Where A's 40 minutes went: spec and red 22, green 8, contract 10. Writing the test is still the slow part, and that's normal at this stage.
- `labdata.py pace` gives 8.6 for the last three days, but Day 005's figure is pulled down by the time-boxed session. Coding alone ran at 13.5 and 14.5, so **Day 007 is planned at 12**: with your new 30-minute target, that's the drill and the first part of one guided challenge.
- **TDD signals:** red commits on A and C (none on Day 005). **Friction:** none. **Answer sheets:** `a`, opened after your green commit, so it counts as comparing, not as a hint.
- **"Going faster" fix to try next:** `lab watch b` in a second terminal, so you never wait for a test run.

## Learning progress
- **Applied without help:** a response model, string length limits, `parametrize` over pairs, boundary values, asserting the whole body.
- **Needs more practice:** contract files (OpenAPI), commit messages that match the diff.
- **Levels:** unchanged (A 2, B 1, C 2). A and C each have one clean challenge at level 2; one more each moves them up to 3. B stays guided: Day 005's clarity was 2.
