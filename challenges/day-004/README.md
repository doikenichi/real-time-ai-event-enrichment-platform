# Day 004 — Refused fields leave no trace, and your first exploratory session

Phase 0 · Foundations (`ingest-api`: privacy-safe logging; first exploratory session) · total time ≈ 60 min **at your pace** (planned with your pace factor of 5.6, the average of your last three days)

> **Start here.** Yesterday's review is in [`../day-003/REVIEW.md`](../day-003/REVIEW.md) (5 min to read). Day 003 was your best day so far: no hints, every TDD step committed. It found one bug that the tests couldn't see (the labels), and that's drill A.
>
> **Loop:** do the warm-up first, **then** `lab start 004` (the timer shouldn't include the warm-up) → drill A → `bash challenges/day-004/setup.sh` → challenge A → the exploratory session (C-explore) → `lab save "…"` at every red and green → `lab finish`. When you stop, run **`lab feedback`** (2 min; rough times are fine).

| | Challenge | Drill | Level | At your pace |
|---|---|---|---|---|
| A | Refused fields are logged by name, never by value | [drill-a](drill-a.md): test both sides of the labels | 1 · [guide-a](guide-a.md) | 11 + 28 min |
| C-explore | First exploratory session: `POST /events`, Antisocial tour | — | session sheet | 18 min (time-boxed) |
| C-fix | Carried over: "How changes land" in the root `README.md` | — | 3 | 3 min |
| B, C | Carried over: the dashboard shows real readiness (F2); the first CircleCI pipeline | — | — | B tomorrow, then C |

---

## A — Backend: refused fields are logged without their values (≈39 min with drill A)
**Level:** 1 (guided) · **New concepts:** pytest's `caplog` fixture, and a module logger with structured fields (`extra`). The drill has no new concepts.

**Goal:** when a detection is refused for unknown fields, `ingest-api` writes **one** warning log that names the fields, and no log record ever contains their values.
**Feature:** **F1** "Simulated cameras send detections and heartbeats" (wave 1), journey step *J2: the back-door camera's detection reaches Watchful at 02:14*, where a misconfigured camera's refusals must be visible to Dev without copying identity data. It prepares **F6** (privacy guard, wave 2).
**Serves:** goals 5 (privacy by design, ADR-0007; OWASP logging), 4 (testing what the code *writes*, not only what it returns) and 1 (Python, current stdlib APIs). Job: "secure, observable services" (Foci); for QA/SDET roles, testing logs as an output.
**Context:** builds on your Day 003 handler in `services/ingest-api/src/ingest_api/app.py`; it changes nothing in the answer. The spec is `openspec/changes/log-rejected-fields-safely/`. Phase 4 adds OpenTelemetry, JSON log output and a counter metric on top of the same record.
**Industry standard:** the standard library's `logging` with one logger per module (`getLogger(__name__)`) and fields passed with `extra` is the baseline every Python logging tool (structlog, OpenTelemetry's log bridge) builds on. OWASP's Logging Cheat Sheet lists personal data and sensitive values among the data to **exclude** from logs (remove, mask or hash them). pytest 9.2 (in `uv.lock`) captures records with the `caplog` fixture. In Node.js, the parallel is pino with its `redact` option, which you'll use in `camera-health`.
- [Python: Logging HOWTO](https://docs.python.org/3/howto/logging.html)
- [pytest: how to manage logging (`caplog`)](https://docs.pytest.org/en/stable/how-to/logging.html)
- [OWASP Logging Cheat Sheet, "Data to exclude"](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

**Book reference:** FP (2nd ed.), ch. 18, "with, match, and else Blocks": the `with` statement and context managers, the shape behind your `async with client() as http` and `with pytest.raises(...)`, which you already write every day. Drill A: DDIA (2nd ed.), ch. 5, "Encoding and Evolution": a published schema is a promise to its readers, so its `enum` must match the spec before anyone depends on it.

### Concepts practised
#### A notebook of log records (industry terms: **pytest fixture**, **`caplog`**, **log assertions**)
- **In simple words:** pytest collects every log line your code writes during a test, so the test can check what was logged, and what wasn't.
- **Why it matters here:** the privacy rule is about something the API never returns: the logs. Only a test can watch them.
- **Words you'll hear:** *fixture*, *log capture*, *testing side effects*, *observability testing*.
- **Learn more:** [pytest: `caplog`](https://docs.pytest.org/en/stable/how-to/logging.html) · [pytest: fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html)
- **Status:** new

#### A fixed message with named fields (industry terms: **structured logging**, **PII redaction**, **log levels**)
- **In simple words:** log a short, fixed message plus named fields you choose one by one, never a whole object that might carry personal data.
- **Why it matters here:** `exc.errors()` carries the refused value in `input`. Logging it would copy a face embedding into the monitoring stack.
- **Words you'll hear:** *structured logs*, *log injection*, *data minimisation*, *redaction*, *PII*; in Node.js, *pino* and *redact paths*.
- **Learn more:** [Python: Logging HOWTO](https://docs.python.org/3/howto/logging.html) · [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- **Status:** new

#### Review: `pytest.mark.parametrize`, `Literal`, equivalence partitioning (allowed *and* refused values), the exception handler
- **Status:** review (Day 002–003). Drill A practises the first three; the challenge extends the handler.

**0. Drill A (≈11 min):** [drill-a.md](drill-a.md). It fixes the label list, so today's tests and the exploratory session send real labels.
**1. Spec (≈2 min):** add the scenario *"two unknown fields are named in one log record"* to `openspec/changes/log-rejected-fields-safely/specs/event-ingest/spec.md`.
**2. Red (≈8 min):** `bash challenges/day-004/setup.sh` appends `test_an_identity_attribute_is_logged_without_its_value` to `services/ingest-api/tests/test_events_api.py`. Write `test_two_unknown_fields_are_named_in_one_log_record` under it → `lab test a log`: **2 failed**, `assert 0 == 1`.
**3. Green → refactor (≈12 min):** a module logger in `services/ingest-api/src/ingest_api/app.py`; in the handler, one `logger.warning("detection_rejected", extra={"refused_fields": [...]})` with the names of `extra_forbidden` errors, only when there are some.
**4. Docs (≈4 min):** arc42 §8 in `docs/architecture/README.md`: "Logging without personal data" (the guide has a worked example on a different topic).

**Done when:**
```bash
lab test a              # 26 passed (5 health + 14 events + 7 events API)
lab check a             # ruff and mypy --strict clean
openspec validate log-rejected-fields-safely --strict
```
<details><summary>Hint: where's the field name?</summary>In each error's <code>loc</code>: the last part. guide-a, step 3, has four more hints.</details>

---

## C-explore — Exploratory session (in C's slot): `POST /events` with hostile input (≈18 min, time-boxed)
**Charter:** Explore `POST /events` with malformed, wrong-type and hostile detections to discover what a camera developer sees when a detection is refused, and whether any refused value, or anything else, leaks into the answer or the logs.
**Tour:** **Antisocial** (EST ch. 4, the seedy district): do the opposite of what a polite client would. Send what the API doesn't expect: wrong types, missing parts, the wrong content type, things that aren't JSON. It fits the week: `POST /events` is new, and its whole job is to refuse safely.
**Persona:** **Dev**, writing the camera simulator, reading every answer in a terminal: "can I tell what I did wrong, and fix it?"
**Feature:** F1 (wave 1), J2; it also checks the privacy promise of F6.
**Serves:** goals 4 (exploratory testing, EST) and 2 (QA/SDET: charters, tours, session-based test management).
**Book reference:** EST, ch. 3, "Exploratory Testing in the Small" (varying user input and state: the inputs a developer forgot) and ch. 4, "Exploratory Testing in the Large" (the tours; the Antisocial tour is in the seedy district). The book's examples are 2009 desktop apps; here the "input field" is a JSON body.
**Industry standard:** session-based test management (Jonathan and James Bach): a charter, a time box, notes as you go, and a debrief. The tour gives the session a direction; the time box keeps it short.
- [Session-based testing (overview and origins)](https://en.wikipedia.org/wiki/Session-based_testing)
- This repo: [`docs/testing/exploratory/README.md`](../../docs/testing/exploratory/README.md) (tours for this product, the sheet format)

### Concepts practised
#### A mission, a clock and a route (industry terms: **charter**, **time-boxed session**, **tour**)
- **In simple words:** exploring with a goal (the charter), a fixed time (the time box) and a style (the tour), and writing down what you see as you go.
- **Why it matters here:** scripted tests check what we thought of. A session finds what nobody wrote a test for, such as yesterday's label bug.
- **Words you'll hear:** *SBTM*, *PROOF debrief*, *heuristics*, *test notes*, *bug advocacy*.
- **Learn more:** [`docs/testing/exploratory/README.md`](../../docs/testing/exploratory/README.md) · [Session-based testing](https://en.wikipedia.org/wiki/Session-based_testing)
- **Status:** new in this lab (you know exploratory testing from QA; the tours are new)

**Setup (≈2 min):**
```bash
uv run --package ingest-api python -i challenges/day-004/explore.py
```
You get a `>>>` prompt with `send(...)`, `send_raw(...)`, `get(...)` and `VALID`, the J2 detection. Log records print as `LOG …` lines. Open `docs/testing/exploratory/sessions/day-004.md` beside it: the charter is filled in; your notes go under **Notes**.

**Session (≈12 min):** start with `send(VALID)`, and **read the whole answer slowly**. Then vary **one thing at a time**. Some starting ideas, with no expected results:
- the wrong *type* for each field (a number for `camera_id`, a string for `confidence`, a list for `label`)
- the wrong *shape* (`send([])`, `send(None)`, `send({})`, a nested object)
- not JSON at all (`send_raw('{"event_id": ')`, `send_raw("")`, the wrong content type)
- the same detection twice; a date that doesn't exist; a very long `camera_id`
- for each refusal: would Dev know what to fix? Did any value come back, or show up in a `LOG` line?

**Debrief (≈4 min):** fill in **Bugs** and **Debrief (PROOF)** in the session sheet. For each bug: open a GitHub issue (label `bug`), and write the title of the regression scenario that would catch it in the table (it becomes a `@regression` feature once `tests/e2e` exists, the Phase 0 C milestone).

**After your debrief** (not before): compare with `lab answer c-explore`.

**Done when:** `docs/testing/exploratory/sessions/day-004.md` has at least 5 notes, the bug table (or "no bugs found", with why you're confident), and all five PROOF lines; `lab save "exploratory session: POST /events, Antisocial tour"`.

---

## C-fix — "How changes land", for real this time (≈3 min)
**Level:** 3. You did it on Day 003, but it never reached `main` (probably no `lab save`). If it's still on your machine, `git status` shows it: save it. If not, redo it: move your paragraph from `challenges/day-002/README.md` into the root `README.md`, under `## Security`, as `### How changes land`, and delete it from the challenge README.

**Done when:** `grep -c "### How changes land" README.md` → `1`, `grep -c "applied with" challenges/day-002/README.md` → `0`, and `lab save "README: how changes land"`.

---

## Stretch (optional)
- A: problem details only for errors. Make the `/readyz` success answer `{"status": "ready"}`, test-first (the review's issue 3).
- A: should a detection refused for a **bad confidence** (no unknown fields) also write a log? Add a scenario either way, and the test that pins it.
- C-explore: a second 10-minute session, **Couch Potato** tour (defaults, empty and minimal input), same charter.

## Interview drill (optional, ≈5 min, outside the 60 min) · full stack angle
> **A teammate wants to debug refused events by logging the whole request body at `DEBUG` level, "only in development". What do you say, and how do you make the safe path the easy one?**

Use today as evidence: the `input` inside `exc.errors()`, your test that checks *every* attribute of *every* record, and arc42 §8. Then go wider: configuration drift (a "dev only" level reaching production), logs copied into third-party tools, allow-listing fields instead of deny-listing, redaction in the logger itself (pino `redact`, structlog processors), and a test that fails the build when a known secret or identity value appears in captured logs. Write your answer in `docs/interview/README.md` under "Practice answers".

**Coming next:** Day 005 (B) the dashboard shows `ingest-api`'s real readiness (F2), then the first CircleCI pipeline (C).

## After merging
`openspec archive log-rejected-fields-safely -y` (drill A archives `accept-every-detection-label`). `openspec list` shows what's left: archive `accept-camera-detections` too if it's still there.

**When you stop for the day:** `lab feedback` (2 min). Tell it how long the warm-up took, too.
