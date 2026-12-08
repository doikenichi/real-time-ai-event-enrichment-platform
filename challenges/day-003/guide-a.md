# Guide for Challenge A: `POST /events`, one tiny step at a time

Level 1 (guided). Same rules as before: one idea per step, an example on a *different* problem, then your turn and a check. Commit at every red and green step with `lab save "…"` (in the terminal). Open hints one at a time. Stuck for 10 minutes? Ask Claude or Codex: *"explain step N of day-003 guide-a, don't give me the code"*.

Time: about 35 minutes at your pace, after drill A (20 min). All paths are written from the repo root.

**Fast path** (read the full steps only when you need them):
1. Drill A is done and committed (`lab test a` → 15 passed). The timer is running (`lab start 003`).
2. Add the "two unknown fields" scenario to `openspec/changes/accept-camera-detections/specs/event-ingest/spec.md`.
3. `bash challenges/day-003/setup.sh`, write `test_two_unknown_fields_are_both_named`, then `lab test a events_api` → **5 failed**. Commit the red.
4. In `services/ingest-api/src/ingest_api/app.py`: a `POST /events` route with `status_code=202`, then an `@app.exception_handler(RequestValidationError)` that answers 422 problem details with `errors: [{pointer, reason}]` → **5 passed**.
5. Add `POST /events` to `docs/contracts/openapi.yaml`, run `lab check a` and `openspec validate accept-camera-detections --strict`, then `lab finish`.

---

## Step 1: Your spec refinement (3 min)
Open `openspec/changes/accept-camera-detections/specs/event-ingest/spec.md`. Read the two requirements: a valid detection gets `202`, and an invalid one gets `422` problem details **without its values**.

**Your turn:** replace the TODO comment with the scenario **"two unknown fields are both named"**: a detection with `face_embedding` **and** `plate_number`. What should the client see: both pointers, in **one** response? Write it in GIVEN / WHEN / THEN, like the others.

**Check:** `openspec validate accept-camera-detections --strict` → `Change 'accept-camera-detections' is valid`.

---

## Step 2: Red, including your own test (5 min)
```bash
bash challenges/day-003/setup.sh
```
It copies `services/ingest-api/tests/test_events_api.py`. Read it now. Notice:
- `client()` builds the app with **no** readiness checks (`[]`). These tests are about events, not health.
- `http.post("/events", json=...)` sends a dict as a JSON body, like a camera would.
- `pointers(body)` collects the `"pointer"` of every error, so a test can compare them with a list.
- `FACE_EMBEDDING not in response.text` is the privacy rule, checked on the **raw text** of the response, so the value can't hide anywhere in it.

**Your turn:** at the TODO at the end, write **`test_two_unknown_fields_are_both_named`**. Copy the shape of the identity test. Send both fields, and assert the pointers. Pydantic reports errors in the order of the fields in the input, so `["#/face_embedding", "#/plate_number"]` works if you send them in that order.

**Check:** `lab test a events_api`. **Expected:** `5 failed`. The first one says `assert 404 == 202`: there's no `/events` route yet. Every test fails **because the feature is missing**, which is the right reason.
**Commit:** `lab save "failing tests: POST /events accepts detections and refuses without values"`

<details><summary>Hint: my new test passes already</summary>It can't, yet: there's no route, so every request gets 404. If it passes, check that it asserts on <code>response.status_code == 422</code> and the pointers.</details>

---

## Step 3: New idea 1, a route that takes a model (6 min)

**Idea: a request body as a Pydantic model.** Yesterday, `CameraDetection.model_validate(...)` checked a dict. FastAPI can do that *for you*: when a route function has a parameter whose type is a Pydantic model, FastAPI reads the JSON body, validates it with that model, and only calls your function if it's valid. Your function receives a checked object, never raw JSON. That's the guard at the door from Day 002, now standing at the HTTP door.

**`202 Accepted`** means "I've taken it, and I'll process it later". It fits an event API: `ingest-api` doesn't analyse the detection while the camera waits. It will hand it to Kafka in Phase 1. (`201 Created` would promise that a resource exists at a URL, which isn't true here.)

**Example (a different problem: a pizza shop):**
```python
@app.post("/orders", status_code=202)              # 1. POST, and the success status
async def place_order(order: PizzaOrder) -> dict[str, str]:   # 2. the body, validated
    return {"order_id": str(order.order_id)}        # 3. a small answer
```
1. `@app.post` registers a route for POST requests, like `@app.get` for the probes. `status_code=202` replaces the default `200`.
2. Because `PizzaOrder` is a Pydantic model, FastAPI treats `order` as the **request body**.
3. Answer with something small and safe. The order id is fine. Echoing the whole order back is not a habit to start with.

**Your turn:** inside `create_app` in `services/ingest-api/src/ingest_api/app.py`, add `POST /events`, taking a `CameraDetection` (import it from `ingest_api.events`). Answer with the detection's `event_id` as a string, or `{"status": "accepted"}`.

**Check:** `lab test a accepted` → **2 passed** (the model test from Day 002 and the new API test). The other API tests still fail: FastAPI's default 422 is `application/json`, not problem details.
**Commit:** `lab save "POST /events accepts a camera detection"`

<details><summary>Hint: 422 instead of 202</summary>Your test's detection is valid, so the model must be the right one. Check that the route's parameter type is <code>CameraDetection</code> and that drill A's <code>AwareDatetime</code> got the <code>-06:00</code> offset (it's in <code>VALID_DETECTION</code>).</details>

---

## Step 4: New idea 2, one translator for every refusal (12 min)

**Idea: an exception handler.** When the body is invalid, FastAPI raises a `RequestValidationError` **before** your route runs. Its default handler turns it into a `422` with a `detail` list. Paste this into the terminal once to see what that list holds (it's the same error data Pydantic gave you in the drill):
```bash
uv run --package ingest-api python - <<'EOF'
from pydantic import ValidationError
from ingest_api.events import CameraDetection
try:
    CameraDetection.model_validate({"face_embedding": "0.12,0.98,0.33"})
except ValidationError as error:
    print(error.errors()[-1])
EOF
```
You'll see `'type': 'extra_forbidden'`, `'loc': ('face_embedding',)`, `'msg': …` and **`'input': '0.12,0.98,0.33'`**. That `input` is the problem: the default 422 sends it straight back to the client. For a face embedding, that's identity data on the wire (ADR-0007).

An **exception handler** replaces the default answer for one kind of exception, everywhere in the app, in one place.

**Example (a different problem: a library app):**
```python
class BookNotFound(Exception):
    def __init__(self, isbn: str) -> None:
        self.isbn = isbn

@app.exception_handler(BookNotFound)                          # 1. which exception
async def book_not_found(request: Request, exc: BookNotFound) -> JSONResponse:   # 2. what to answer
    return JSONResponse(
        status_code=404,
        media_type="application/problem+json",
        content={"type": "about:blank", "title": "Not Found", "status": 404,
                 "detail": "No book has that ISBN."},          # 3. no internals, no stack trace
    )
```
1. The decorator registers the handler for `BookNotFound`, and for every route in the app.
2. FastAPI calls it with the request and the exception, and sends back whatever it returns.
3. It's an RFC 9457 problem: `type`, `title` (the status's name), `status`, and a short `detail`.

**Your turn:** in `create_app`, register a handler for `RequestValidationError` (import it from `fastapi.exceptions`, and `Request` from `fastapi`). It answers `422` with `application/problem+json` and:
- `type` `"about:blank"`, `title` `"Unprocessable Content"` (the name RFC 9110 gives 422), `status` `422`, and a short `detail`
- an `errors` list with one entry per `exc.errors()` item: `{"pointer": …, "reason": …}`

Two rules for each entry:
- **`pointer`** is a JSON Pointer as a URI fragment: `"#/face_embedding"`. FastAPI's `loc` for a body field is `("body", "face_embedding")`, so skip the first part and join the rest with `/`.
- **`reason`** is the error's **`type`** (`"extra_forbidden"`). Not `input`, which is the value. And not `msg` either: some Pydantic messages quote part of the input (an invalid UUID's message shows the bad character). A fixed code is safe and easy for a producer to test against.

**Check:** `lab test a events_api` → **5 passed**. Then `lab test a` → **20 passed**.
**Commit:** `lab save "invalid detections get problem details without values"`

<details><summary>Hint 1: the shape of the list</summary>A list comprehension, like the <code>tasks</code> list in <code>/readyz</code>: <code>[{...} for error in exc.errors()]</code>.</details>
<details><summary>Hint 2: building the pointer</summary><code>error["loc"][1:]</code> drops <code>"body"</code>. The parts can be numbers (list positions), so turn each into a string before <code>"/".join(...)</code>, then put <code>"#/"</code> in front.</details>
<details><summary>Hint 3: <code>test_problem_details_have_the_standard_members</code> fails with a KeyError</summary>The body is still FastAPI's default (<code>{"detail": [...]}</code>). Check that the decorator is <code>@app.exception_handler(RequestValidationError)</code> and that it's inside <code>create_app</code>, where <code>app</code> exists.</details>

---

## Step 5: Refactor, while green (3 min)
Two small improvements, with the tests green after each:
- Your 422 builder and the `ERROR_RESPONSE` constant both build problem details. Yesterday's review suggested a function that **builds** a new response each time, instead of one shared object. If you'd like, write `problem(status, title, **extra)` and use it for the 503 and the 422.
- Run `lab check a` → ruff and mypy `--strict` clean.

**Commit (if you changed something):** `lab save "one problem details builder"`

---

## Step 6: Docs, the contract (4 min)
Open `docs/contracts/openapi.yaml`. The health probes and the two problem schemas are there already. At the TODO, add the `POST /events` path: a `requestBody` that points to `./schemas/camera-detection.v1.json`, a `"202"` response, and a `"422"` response with `application/problem+json` and the `ValidationProblem` schema. Copy the shape of `/readyz`.

**Check:** `lab test a` still passes, and the file is valid YAML: `uv run --package ingest-api python -c "import yaml, sys; yaml.safe_load(open('docs/contracts/openapi.yaml')); print('ok')"` → `ok`. (If `yaml` isn't installed, skip this check: the review reads the file.)
**Commit:** `lab save "OpenAPI: POST /events"`

Then `openspec validate accept-camera-detections --strict`, and `lab finish`.

---

## Glossary
- **Request body:** the data sent with a POST, here JSON.
- **`202 Accepted`:** "taken for processing later"; nothing is promised about the result yet.
- **Exception handler:** a function that turns one kind of exception into an HTTP answer, for the whole app.
- **Problem details (RFC 9457):** the standard JSON shape for HTTP errors: `type`, `title`, `status`, `detail`, plus extensions such as `errors`.
- **Extension member:** an extra field in problem details, such as `errors`. Clients must ignore extensions they don't know.
- **JSON Pointer (RFC 6901):** a path to a place inside a JSON document, such as `/face_embedding`; with `#` in front, it's written as a URI fragment.

## Learn more
- [FastAPI: request body](https://fastapi.tiangolo.com/tutorial/body/) · [handling errors, including overriding `RequestValidationError`](https://fastapi.tiangolo.com/tutorial/handling-errors/)
- [RFC 9457, Problem Details for HTTP APIs, §3 (members and extensions)](https://www.rfc-editor.org/rfc/rfc9457.html#section-3)
- [MDN: 202 Accepted](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/202) · [MDN: 422 Unprocessable Content](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/422)
