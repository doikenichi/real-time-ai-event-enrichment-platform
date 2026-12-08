# Day 003 — `POST /events`: the first door into Watchful

Phase 0 · Foundations (`ingest-api`: `POST /events` with Pydantic v2 models) · total time ≈ 60 min **at your pace** (planned with your measured pace factor of 5.0; see the Day 002 review)

> **Start here.** Yesterday's review is in [`../day-002/REVIEW.md`](../day-002/REVIEW.md) (5 min to read). It found a test that was green for the wrong reason, and I found a planning error on my side: Day 002 was sized at about half your real time. So **today is one guided challenge with its drill, plus a 5-minute fix**. B and C wait their turn; they're carried over, not dropped.
>
> **Loop:** merge this PR (**Rebase and merge**), then **`lab start 003` before anything else** (yesterday's drill wasn't timed), drill A, `bash challenges/day-003/setup.sh`, … `lab save "…"` at every red and green (in the terminal) … `lab finish`. Fill in [`FEEDBACK.md`](FEEDBACK.md) at the end (2 min, rough times are fine).

| | Challenge | Drill | Level | At your pace |
|---|---|---|---|---|
| A | `POST /events`: accept detections, refuse without echoing values | [drill-a](drill-a.md): make the green tests prove the rules | 1 · [guide-a](guide-a.md) | 20 + 35 min |
| C-fix | "How changes land" goes into the root `README.md` | — | 3 | 5 min |
| B, C | carried over: dashboard with real readiness data (F2); first CircleCI pipeline | — | — | next days |

There's no exploratory session yet: after today, `POST /events` exists, so the first one (EST ch. 3, on `ingest-api`) is planned for this week.

---

## A — Backend: `POST /events` (≈55 min with drill A)
**Level:** 1 (guided) · **New concepts:** a POST route with a Pydantic body, and an exception handler that turns validation errors into problem details. The drill has no new concepts: it's practice.

**Goal:** a camera can send a `CameraDetection` to `POST /events` and get `202`. An invalid one gets `422` problem details that point to each bad field, and never repeat the refused value.
**Feature:** **F1** "Simulated cameras send detections and heartbeats" (wave 1), the journey step *J2: the back-door camera's detection reaches Watchful at 02:14*. It prepares **F6** (privacy guard, wave 2).
**Serves:** goals 1 (Python and async FastAPI with current APIs), 5 (privacy by design, ADR-0007; OWASP API3), 3 and 4 (spec → test → code → contract). Job: "design and build production-grade APIs" (Foci); for QA/SDET roles, proving a test fails for the right reason.
**Context:** the model is Day 002's `CameraDetection` (fixed in drill A). The probes from Day 001 live in the same `create_app`. Next, Day 004 adds the warning log for refused fields (`log-rejected-fields-safely`), and Phase 1 hands accepted detections to Kafka.
**Industry standard:** validate at the boundary and answer errors with **RFC 9457 problem details**, which replaced RFC 7807 in 2023. RFC 9457 §3.2 shows exactly this pattern: a `422` with an `errors` extension, each entry with a JSON Pointer to the field. Its security section asks that error content be "carefully vetted" so it leaks nothing. FastAPI's default 422 copies each refused value into an `input` field; the FastAPI docs show how to override the `RequestValidationError` handler. FastAPI 0.165 (November 2026) and Pydantic 2.14 are the current releases in `uv.lock`.
- [RFC 9457: Problem Details for HTTP APIs, §3.2 extension members and §5 security](https://www.rfc-editor.org/rfc/rfc9457.html#section-3.2)
- [FastAPI: handling errors, overriding the request validation handler](https://fastapi.tiangolo.com/tutorial/handling-errors/)
- [OWASP API Security Top 10 (2023): API3, Broken Object Property Level Authorization](https://owasp.org/API-Security/editions/2023/en/0xa3-broken-object-property-level-authorization/)

**Book reference:** APP, ch. 4, "Our First Use Case: Flask API and Service Layer": the web layer should be thin, so it only parses the request, hands it on and translates the outcome into HTTP. Your route and your one error handler are exactly that. The book uses Flask (2020); you apply the same idea with FastAPI, where the model does the parsing. Drill A: DDIA (2nd ed.), ch. 9, on unreliable clocks: a timestamp without an offset can't be placed on one timeline.

### Concepts practised
#### The front door that takes a package (industry terms: **REST endpoint**, **request body**, **202 Accepted**)
- **In simple words:** a URL that accepts data with a POST. FastAPI checks the data with your model before your code runs, and `202` says "taken, I'll process it later".
- **Why it matters here:** every camera event in Watchful enters through this door.
- **Words you'll hear:** *POST vs PUT*, *asynchronous processing*, *idempotency key* (Phase 1), *payload*.
- **Learn more:** [FastAPI: request body](https://fastapi.tiangolo.com/tutorial/body/) · [MDN: 202 Accepted](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/202)
- **Status:** new

#### One translator for every refusal (industry terms: **exception handler**, **RFC 9457 problem details**, **error contract**)
- **In simple words:** one function, registered once, that turns a kind of error into the same, safe answer everywhere.
- **Why it matters here:** the default answer would echo a face embedding back to the client. One handler fixes it for every route, now and later.
- **Words you'll hear:** *global error handling*, *JSON Pointer*, *information leakage* (CWE-209), *`application/problem+json`*.
- **Learn more:** [FastAPI: handling errors](https://fastapi.tiangolo.com/tutorial/handling-errors/) · [RFC 9457 §3](https://www.rfc-editor.org/rfc/rfc9457.html#section-3)
- **Status:** new

#### Review: "was it ever red?", `Literal`, `pytest.mark.parametrize`, Pydantic constraints, problem details only for errors
- **Status:** review (Day 002). Drill A practises all of them.

**0. Drill A (≈20 min):** [drill-a.md](drill-a.md). It fixes yesterday's time-zone test and the label, which this challenge reuses: the API is only as strict as its model.
**1. Spec (≈3 min):** add the scenario *"two unknown fields are both named"* to `openspec/changes/accept-camera-detections/specs/event-ingest/spec.md`.
**2. Red (≈5 min):** `bash challenges/day-003/setup.sh` copies `services/ingest-api/tests/test_events_api.py`. Write `test_two_unknown_fields_are_both_named` in it → 5 failed.
**3. Green → refactor (≈21 min):** in `services/ingest-api/src/ingest_api/app.py`, `@app.post("/events", status_code=202)` taking a `CameraDetection`; then `@app.exception_handler(RequestValidationError)` answering `422` problem details with `errors: [{"pointer": "#/<field>", "reason": "<error type>"}]`, never `input` or `msg`.
**4. Docs (≈4 min):** `docs/contracts/openapi.yaml`: add `POST /events` (202, and 422 with the `ValidationProblem` schema, already defined).

**Done when:**
```bash
lab test a              # 20 passed (5 health + 10 events + 5 events API)
lab check a             # ruff and mypy --strict clean
openspec validate accept-camera-detections --strict
```
<details><summary>Hint: where do the pointers come from?</summary>From each error's <code>loc</code>. For a body field FastAPI gives <code>("body", "face_embedding")</code>. guide-a, step 4, has three more hints.</details>

---

## C-fix — "How changes land", in the right README (≈5 min)
**Level:** 3 (hinted). Yesterday's docs paragraph went into `challenges/day-002/README.md`. That was my instruction's fault: it didn't say which README.

**Goal:** the root `README.md` (at the top of the repo) explains how changes land on `main`, and why.
1. Move your paragraph from `challenges/day-002/README.md` into the root `README.md`, under `## Security`, as a `### How changes land` subsection. Delete it from the challenge README.
2. `lab save "README: how changes land"` (in the terminal).

**Done when:** `grep -c "### How changes land" README.md` → `1` (it prints `0` now: that's the red), `grep -c "applied with" challenges/day-002/README.md` → `0`, and `scripts/check-repo-baseline.sh` → `All checks passed.`
<details><summary>Stretch (5 min): test your own scenario</summary>Your spec says "the local ruleset file declares only rebase merges", but nothing checks the <em>file</em>. Add one <code>check</code> line to <code>scripts/check-repo-baseline.sh</code> that runs <code>jq</code> on <code>.github/rulesets/protect-main.json</code>. The Day 002 review shows the filter.</details>

---

## Stretch (optional)
- A: give `camera_id` `min_length=1` and `max_length=64`, test-first (the end of drill A).
- A: send a body that isn't JSON at all (`content="not json"`). What does your handler answer, and what's the pointer? Is that a good answer for a camera developer?
- B (from the review, 5 min): make the home page test compare the *names* with `MONITORED_SERVICES`, and fix "degraded" in `web/dashboard/README.md`.

## Interview drill (optional, ≈5 min, outside the 60 min) · QA/SDET angle
> **A teammate's new test, "timestamps without a time zone are rejected", is green on the first run. How do you check it's green for the right reason, and what practices stop tests like that from reaching `main`?**

Use yesterday as evidence: the `"observed_at "` key, the red you saw in drill A step 2, and asserting the reason (`timezone_aware`) instead of any `ValidationError`. Then go wider: the red step in TDD and red commits in review, specific assertions, mutation testing (mutmut, Stryker), and test-data builders that make a typo impossible. Write your answer in `docs/interview/README.md` under "Practice answers". It gets reviewed tomorrow.

**Coming next (Day 004, A):** the same refusal also writes one warning log that names the fields and never their values (`openspec/changes/log-rejected-fields-safely/`, tested with pytest's `caplog`). Then the first exploratory session on `POST /events`.

## After merging
`openspec archive accept-camera-detections -y` (drill A already archives `add-camera-detection-event`, and `show-service-status-on-home` and `require-rebase-merges` too if they're still open: `openspec list` shows what's left).
