# Day 006 — The answer tells the truth: the real event id, and your bug as a regression test

Phase 0 · Foundations (`ingest-api`: the 202 answer and the camera id's limits; the dashboard README in step with its spec) · total time ≈ 54 min **at your pace** (planned with your coding pace factor of 9.0; see the review's "Pace" section)

> **Where you are (updated 15 December).** Drill A is **done**, and the B-fix is nearly there. Left: B-fix (2 min) → [A](guide-a.md), from step 1 (27 min) → [C](guide-c.md) (14 min): **about 43 minutes at your pace**, and two sittings are fine. The review so far is in [REVIEW.md](REVIEW.md). Run `lab pull`, then `lab start 006`.

> **Start here.** Day 005's review is in [`../day-005/REVIEW.md`](../day-005/REVIEW.md) (5 min to read). B is done and the code is good; the session found a real bug, and today's C turns it into a regression test. The C-fix is **finished for you**: the instruction was unclear three times, which is my error, not yours.
>
> **Loop:** warm-up first, **15 minutes at most** (yesterday's took 60), **then** `lab start 006` → B-fix → drill A → challenge A → C → `lab save "…"` at every red **and** green → `lab finish`. When you stop, run **`lab feedback`** (2 min; rough times are fine, and say how long the warm-up took).
>
> **New rule for today:** stuck for **10 minutes** on a step? Open the next hint. 20 minutes? Ask the AI tutor ("explain step N of day-006 guide-a, don't give me the code").

| | Challenge | Drill | Level | At your pace |
|---|---|---|---|---|
| B-fix | The dashboard README and spec say what the code does: **README left** | — | 1 (exact steps below) | 2 min left |
| A | The 202 answer names the detection's own `event_id` | [drill-a](drill-a.md): the 202 answer as a type, **done** | 2 · [guide-a](guide-a.md) | 27 min left |
| C | Your session's bug #1 becomes an issue and a regression test | — | 2 · [guide-c](guide-c.md) | 14 min |
| B, A | Next: the home page shows the real state, with the first Playwright e2e scenario (B); the rejection log names only `extra_forbidden` fields (A) | — | — | Day 007 |

---

## B-fix — The README and the spec say what the code does (≈4 min, first)
**Level:** 1 (exact steps). **Feature:** F2 (wave 1), J1. **Serves:** goal 3 (spec, code and docs agree). **Book reference:** DOET (revised ed.), ch. 1, "The Psychopathology of Everyday Things": a wrong signifier is worse than none. A README that says "no response → Unknown" sends the next developer the wrong way.

Your first pass (`ddc8c53`) fixed the specs. Two things are left, both in `web/dashboard/README.md`, "What it shows" (≈2 min):

1. **The table.** Open `openspec/specs/dashboard-status/spec.md` and read the requirement "The state comes from the service's readiness answer". Which state does it give for `503`? Move `503` to that row, and write the whole range the spec names, not only one number. Keep "no response" where you put it: that's right.
2. **The sentence above the table.** It says the states "are fetched live". Not yet: the page shows a fixed value from `web/dashboard/lib/services.ts`. Say what's true today, and that the state will come from `fetchServiceState` in `web/dashboard/lib/readiness.ts` once the page calls it (Day 007).

*(Corrected on 15 December: the old steps named two `TODO` comments but the check wanted none in any spec. The mentor removed all five; their scenarios were already written.)*

**Done when:** each row of the table matches a requirement in the spec, and
```bash
grep "503" web/dashboard/README.md                        # not in the "unknown" row
grep -c "TODO (learner" openspec/specs/*/spec.md          # 0 for each file
openspec validate --specs --strict                        # every spec valid
lab save "dashboard README: 5xx means unavailable"
```

---

## A — Backend: the 202 answer names the detection's own `event_id` (≈36 min with drill A)
**Level:** 2 (supported) · **New concepts:** serializing a model for the wire (`model_dump(mode="json")`, in the drill), and a **response model** (the route's return type, in the challenge). One per part.

**Goal:** `POST /events` answers `202` with exactly `{"event_id": "<the detection's own event_id>"}`, described by a Pydantic model, and tested on the whole body.
**Feature:** **F1** "Simulated cameras send detections and heartbeats" (wave 1), journey step *J2: the back-door camera's detection reaches Watchful at 02:14*. Dev's simulator reads the answer to know which detection landed; the id is what later lets Kafka consumers drop duplicates.
**Serves:** goals 1 (Python, FastAPI's current API), 3 (spec → test → code → contract) and 8 (the event id as the idempotency key, the first step of the Kafka thread). Job: "RESTful API design and integration" (Foci full stack posting); for QA/SDET roles, "assert the contract, not just the status".
**Context:** builds on your Day 003 route in `services/ingest-api/src/ingest_api/app.py` (it returns `{"event_id ": "123"}`: see the review) and Day 002's `CameraDetection` in `services/ingest-api/src/ingest_api/events.py`. The spec is `openspec/changes/return-the-accepted-event-id/`.
**Industry standard:** FastAPI uses a path operation's **return type** as its response model: it validates the returned data, serializes it with Pydantic, filters it to the declared fields, and documents it in OpenAPI. Returning a hand-built `JSONResponse` skips all of that, which is how a typo like `"event_id "` slipped through. RFC 9110 defines `202 Accepted` as a request accepted for processing that isn't finished yet; the body should tell the client what it can track, here the event id. Echoing a client-generated id is the same idea as the IETF `Idempotency-Key` draft: the client names the request, so a retry is recognisable.
- [FastAPI: Response Model, Return Type](https://fastapi.tiangolo.com/tutorial/response-model/)
- [RFC 9110, section 15.3.3: 202 Accepted](https://www.rfc-editor.org/rfc/rfc9110#status.202)
- [IETF draft: the Idempotency-Key HTTP header field](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/)

**Book reference:** APP, ch. 4, "Our First Use Case: Flask API and Service Layer" (free at cosmicpython.com): the endpoint stays thin and answers with the identifier the client needs next. APP returns it with Flask's `jsonify` (2020); today FastAPI's response model does it with a type. Drill A: FP (2nd ed.), ch. 5, "Data Class Builders": a class that is mostly fields, declared with type hints; Pydantic's `BaseModel` is one such builder, with validation added.

### Concepts practised
#### Turn an object into what goes on the wire (industry terms: **serialization**, **`model_dump(mode="json")`**)
- **In simple words:** a Python object can hold things JSON doesn't have, like a `UUID`. Before it's sent, it's turned into plain text, numbers, lists and dicts.
- **Why it matters here:** the test compares the answer with the text a client receives, so it must compare JSON-ready values.
- **Words you'll hear:** *serialize / deserialize*, *marshalling*, *DTO* (data transfer object), *wire format*.
- **TypeScript parallel:** `JSON.stringify` and the `Response` body you read on Day 005.
- **Learn more:** [Pydantic: Serialization](https://docs.pydantic.dev/latest/concepts/serialization/) · [Real Python: Pydantic](https://realpython.com/python-pydantic/)
- **Status:** new

#### The answer has a type (industry terms: **response model**, **output validation**, **API contract**)
- **In simple words:** you write what the route returns as a type, `-> EventAccepted`. FastAPI checks the answer against it and writes it as JSON, so a misspelled key can't leave the server.
- **Why it matters here:** the bug was a hand-built answer; a typed answer makes the wrong one impossible to return.
- **Words you'll hear:** *schema*, *contract-first*, *OpenAPI*, *output filtering* (only declared fields leave: a security feature).
- **TypeScript parallel:** your `Promise<ServiceState>` return type on Day 005: the type says what callers get.
- **Learn more:** [FastAPI: Response Model, Return Type](https://fastapi.tiangolo.com/tutorial/response-model/)
- **Status:** new

#### Review: test both sides of a rule, `extra="forbid"`, asserting the reason
- **Status:** review (Day 002, Day 004). The drill's second test is the "other side".

**0. Drill A (≈9 min):** [drill-a.md](drill-a.md). It writes `EventAccepted`, which the route returns.
**1. Spec (≈2 min):** add the scenario *"each detection gets its own event id back"* to `openspec/changes/return-the-accepted-event-id/specs/event-ingest/spec.md`.
**2. Red (≈8 min):** `bash challenges/day-006/setup.sh a`, then write your scenario's test → `lab test a event_id`: **2 failed**, on the body.
**3. Green (≈10 min):** the route returns an `EventAccepted`; its return type is the response model.
**4. Docs (≈5 min):** `docs/contracts/openapi.yaml`, the `202` response gets its body schema.

**Done when:**
```bash
lab test a                                            # all passed
lab check a                                           # ruff and mypy clean
openspec validate return-the-accepted-event-id --strict
```
<details><summary>Hint: where does the id come from?</summary>The route's parameter <code>event</code> is the <code>CameraDetection</code> FastAPI already validated. It has an <code>event_id</code>. guide-a, step 4, has more hints.</details>

---

## C — Your session's bug #1 becomes an issue and a regression test (≈14 min)
**Level:** 2 (supported; down from 3 after the unclear C-fix) · **New concepts:** string length constraints (`Field(min_length=…, max_length=…)`). The rest is review: boundary values (Day 005), parametrize (now over pairs), asserting the reason.

**Goal:** a `camera_id` must be 1 to 64 characters; the bug from your session has a GitHub issue and a regression test named after its scenario.
**Feature:** **F1** (wave 1), J2; it prepares F6 (no unbounded data reaches logs and Kafka keys). **Exploratory loop:** every bug a session finds becomes an issue and a regression test *before* the fix (`docs/testing/exploratory/README.md`).
**Serves:** goals 4 (exploratory testing closes the loop into automation), 5 (secure by default: OWASP API4) and 2 (QA/SDET: bug report, regression test, boundary values). Job: "write clear defect reports and automated regression tests" (QA/SDET postings).
**Context:** your Day 005 session sheet (`docs/testing/exploratory/sessions/day-004.md`), bug #1. The spec is `openspec/changes/limit-camera-id-length/`.
**Industry standard:** OWASP API Security Top 10 (2023), **API4: Unrestricted Resource Consumption**: APIs should set a maximum length for strings and a maximum size for inputs. API scanners such as 42Crunch flag every string schema without `maxLength`. Pydantic 2 turns `Field(min_length=…, max_length=…)` into a check with the reasons `string_too_short` and `string_too_long`, and into `minLength` / `maxLength` in the JSON Schema.
- [OWASP API4:2023 Unrestricted Resource Consumption](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/)
- [Pydantic: string constraints](https://pydantic.dev/docs/validation/latest/api/pydantic/types/#pydantic.types.StringConstraints) · [42Crunch: string schema has no maximum length](https://docs.42crunch.com/latest/content/oasv2/datavalidation/schema/schema-string-maxlength.htm)

**Book reference:** DDIA (2nd ed.), ch. 5, "Encoding and Evolution": tightening a published schema can break producers that were fine yesterday (the proposal's "Compatibility" section says why it's safe today). It's your missed warm-up question from Day 005, now in code. Also EST, ch. 3, "Exploratory Testing in the Small": the input that found the bug.

### Concepts practised
#### Every string gets a ceiling (industry terms: **input length validation**, **`maxLength`**, **resource consumption**)
- **In simple words:** decide the shortest and longest text a field may hold, and refuse anything outside, with a reason.
- **Why it matters here:** a 10,000-character camera id would be copied into every log line, Kafka key and row about that camera.
- **Words you'll hear:** *bounded input*, *defensive validation*, *DoS by payload*, *schema hardening*.
- **TypeScript parallel:** zod's `z.string().min(1).max(64)`, which you'll use at the Node.js services' boundaries.
- **Learn more:** [Pydantic: Fields](https://docs.pydantic.dev/latest/concepts/fields/) · [OWASP API4:2023](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/)
- **Status:** new

#### Review: a bug becomes a regression test first (industry terms: **regression test**, **defect report**, **boundary value analysis**)
- **Status:** review (Day 002 liveness regression; Day 005 boundary values).

Steps are in [guide-c.md](guide-c.md): issue → spec → red → green → contract and session sheet.

**Done when:**
```bash
lab test a camera_id                                  # 4 passed
openspec validate limit-camera-id-length --strict
git diff --stat origin/main -- docs/contracts/schemas/camera-detection.v1.json   # 1 file changed
```
and the session sheet's bug table has the issue number and the test's name.

---

## Stretch (optional)
- A: in your Day 005 session sheet, add the two notes you'd write now about the 202 answer (input → result → question).
- C: what about a camera id of 64 *emoji*? Pydantic counts characters, not bytes. Try it in `python -i` and write one note: is 64 still "short enough for a Kafka key"?

## Interview drill (optional, ≈5 min, outside the 60 min) · ML/AI system design (MLSDI framework, this week's)
> **Design how Watchful decides which camera detections deserve to wake Maya at night: suppress false alarms, keep real intruders.**

Walk the framework: clarify (how many cameras, latency budget for an alert, cost of a missed intruder vs a false alarm), frame it as an ML task (input: a window of detections per camera and zone; output: alert or not, with a reason), data (labels from Maya's "this was nothing" feedback, the privacy limits of ADR-0007), a rule-based baseline first (confidence threshold plus deduplication by `event_id` and time window), evaluation (precision and recall on recorded nights; which one matters more at 02:14?), serving (in the stream, within seconds), and monitoring (drift when a camera is moved or the season changes). Use today as evidence: validated, bounded input is the first data-quality gate. Write your answer in `docs/interview/README.md` under "Practice answers".

**Coming next:** Day 007: (B) the home page awaits `fetchServiceState` with `INGEST_API_URL`, plus the first Playwright e2e scenario; (A) the rejection log names only `extra_forbidden` fields, and arc42 §8.1 names the real tests. Then the first CircleCI pipeline (C, needs a free CircleCI account).

## After merging
`openspec archive return-the-accepted-event-id -y` and `openspec archive limit-camera-id-length -y`, then close your issue with a link to the PR (or write `Fixes #N` in a commit message, which closes it on merge).

**When you stop for the day:** `lab feedback` (2 min). Tell it how long the warm-up took, too.
