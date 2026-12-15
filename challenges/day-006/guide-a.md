# Guide for Challenge A: the 202 answer names the detection's own event id

Level 2 (supported): numbered steps, each with a goal, a check and hints. One example, for the new idea only (the response model). Commit at every red and green with `lab save "…"`. Stuck for 10 minutes? Open the next hint. 20 minutes? Ask Claude or Codex: *"explain step N of day-006 guide-a, don't give me the code"*.

Time: about 27 minutes at your pace, after drill A (9 min). All paths are written from the repo root.

**Fast path** (read the full steps only when you need them):
1. Drill A is done ✅ (your `EventAccepted` is in `events.py`). Add the scenario "each detection gets its own event id back" to `openspec/changes/return-the-accepted-event-id/specs/event-ingest/spec.md`.
2. `bash challenges/day-006/setup.sh a`, write that scenario's test at the TODO → `lab test a event_id` → **2 failed** on the body. `lab save`.
3. The route returns `EventAccepted(...)`, with `-> EventAccepted` as its return type → **2 passed**. `lab save`.
4. `lab check a`; the `202` response's body in `docs/contracts/openapi.yaml`. `lab save`.

---

## Step 1: Your spec refinement (2 min)
**Goal:** replace the TODO comment in `openspec/changes/return-the-accepted-event-id/specs/event-ingest/spec.md` with the scenario **"each detection gets its own event id back"**: GIVEN a detection with a different event id than the back-door one, WHEN it is sent, THEN the body holds *that* id.
**Why it's needed:** the scenario above it uses one id. A route hard-coded to return that one id would pass it. Two different ids prove the answer comes from the detection.
**Check:** `openspec validate return-the-accepted-event-id --strict` → `Change 'return-the-accepted-event-id' is valid`.

---

## Step 2: Red (8 min)
```bash
bash challenges/day-006/setup.sh a
```
It appends `test_the_accepted_answer_names_the_detections_event_id` to `services/ingest-api/tests/test_events_api.py`. Notice it compares the **whole body** with `==`. Day 003's test only checked `status_code`, which is why the typo survived.

**Your turn:** at the TODO, write `test_each_detection_gets_its_own_event_id_back`. Copy the shape of the test above it, with a detection built from `{**VALID_DETECTION, "event_id": OTHER_ID}`, where `OTHER_ID` is any other UUID as text (in a terminal: `python3 -c "import uuid; print(uuid.uuid4())"`).

**Check:** `lab test a event_id`. **Expected:** `2 failed`, and each failure shows the body you got against the one you wanted: `assert {'event_id ': '123'} == {'event_id': '6f1c…'}`. Look at the space after `event_id`: that's the bug. If a test fails on something else (a `NameError`, a `KeyError`), fix the test first.
**Commit:** `lab save "failing tests: the accepted answer names the detection's event id"`

<details><summary>Hint: <code>lab test a event_id</code> runs 0 tests</summary>The filter matches test names. Is your test's name exactly <code>test_each_detection_gets_its_own_event_id_back</code>, and does it start with <code>test_</code>?</details>

---

## Step 3: Green with a response model (10 min) · new idea

**Idea: the route's return type is its answer's contract.** Today the route builds a `JSONResponse` by hand, so FastAPI sends whatever dict you typed, typos included. If the route instead **returns a Pydantic model** and says so in its return type, FastAPI does three things for you: it **checks** the answer against the model, **turns it into JSON** (the drill's `mode="json"`), and **documents** it in the OpenAPI page at `/docs`. The status code stays in the decorator.

Example on a different problem (a library that accepts a book return):
```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class BookReturn(BaseModel):
    isbn: str

class ReturnReceived(BaseModel):
    isbn: str

@app.post("/returns", status_code=202)          # 1. the status code lives here
async def receive_return(book: BookReturn) -> ReturnReceived:   # 2. the answer's type
    return ReturnReceived(isbn=book.isbn)        # 3. a model, not a dict or a JSONResponse
```
1. `status_code=202` in the decorator: every successful answer gets it.
2. `-> ReturnReceived`: FastAPI reads this and uses it as the **response model**.
3. Return the model. FastAPI writes `{"isbn": "…"}` with `application/json`.

**Your turn:** in `services/ingest-api/src/ingest_api/app.py`, change `event_create` so that it returns an `EventAccepted` (import it from `ingest_api.events`, next to `CameraDetection`) built from the detection it received, and says so in its return type. The `JSONResponse` and the hard-coded dict go away.

**Check:** `lab test a event_id` → **2 passed**, then `lab test a` → everything passed (Day 003's status test too).
**Commit:** `lab save "the 202 answer names the detection's event id"`

<details><summary>Hint 1: mypy says the return type is incompatible</summary>The function's return type and what it returns must match. If it still says <code>-&gt; JSONResponse</code>, change it to <code>-&gt; EventAccepted</code>.</details>
<details><summary>Hint 2: the answer is <code>{"event_id": "…"}</code> but the content type test fails</summary>Are you still building a <code>JSONResponse</code> with <code>media_type</code>? Return the model itself; FastAPI's default is <code>application/json</code>.</details>
<details><summary>Hint 3: where's the detection's id?</summary>The parameter <code>event: CameraDetection</code> is already validated; <code>event.event_id</code> is a <code>UUID</code>, exactly the type <code>EventAccepted.event_id</code> wants.</details>

**Refactor (optional, 1 min):** the route's docstring says "Create an event". Does it? It *accepts* one. Green is enough; stop there if you're tired.

---

## Step 4: Check and the contract (5 min)
```bash
lab check a     # ruff and mypy: no errors
```
**Goal:** `docs/contracts/openapi.yaml` describes the answer you now return. Under `/events` → `post` → `responses` → `"202"`, add `content` → `application/json` → `schema` → `$ref: "#/components/schemas/EventAccepted"`, the same shape as the `"422"` response below it. Then add `EventAccepted` under `components` → `schemas`: an `object` with one required property, `event_id`, a `string` in `uuid` format, and `additionalProperties: false`.

**Check:** `python3 -c "import yaml; yaml.safe_load(open('docs/contracts/openapi.yaml'))" && echo valid` → `valid`. Then compare with what FastAPI generates: `uv run --package ingest-api python -c "import json; from ingest_api.app import create_app; print(json.dumps(create_app([]).openapi()['components']['schemas']['EventAccepted'], indent=2))"`.
**Commit:** `lab save "contract: the 202 answer's body"`

<details><summary>Hint: <code>No module named 'yaml'</code></summary>Run the check through uv: <code>uv run --with pyyaml python -c "…"</code>.</details>

**Done when:**
```bash
lab test a                                            # all passed
lab check a                                           # clean
openspec validate return-the-accepted-event-id --strict
```
Then compare with `lab answer a`.

---

## Words from today
- **serialization:** turning an object into a format that can be sent or stored (here JSON); `model_dump(mode="json")`
- **response model:** the type a route returns; FastAPI validates, serializes, filters and documents the answer with it
- **output filtering:** only fields declared in the response model leave the server, so an internal field can't leak by accident
- **202 Accepted:** "I have your request and will process it"; the body tells the client what it can track
- **idempotency key:** an id the client chooses for a request, so a retry of the same request can be recognised (here, the camera's `event_id`)
