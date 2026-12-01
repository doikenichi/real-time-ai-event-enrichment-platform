# Answer sheet: Day 003, challenge A (`POST /events`)

> Verified? **Not run.** FastAPI can't be installed in the mentor's sandbox this run, so the route and the handler were reviewed against the FastAPI docs and the Pydantic error data (which *was* run: the `loc`, `type` and `input` of each error are as shown below). Run `lab test a events_api` → 5 passed, and `lab test a` → 20 passed.

This builds on drill A: the API is exactly as strict as `CameraDetection`, so drill A's `AwareDatetime` and `Literal` are what make bad timestamps and labels come back as `422` here too.

## The answer
The spec scenario, in `openspec/changes/accept-camera-detections/specs/event-ingest/spec.md`:
```markdown
#### Scenario: two unknown fields are both named
- **GIVEN** a detection that also has `face_embedding` and `plate_number`
- **WHEN** it is sent to `POST /events`
- **THEN** the service answers `422` with `application/problem+json`
- **AND** the errors point to `#/face_embedding` and `#/plate_number`, in one response
```
The test, at the end of `services/ingest-api/tests/test_events_api.py`:
```python
@pytest.mark.asyncio
async def test_two_unknown_fields_are_both_named() -> None:
    async with client() as http:
        response = await http.post(
            "/events",
            json={**VALID_DETECTION, "face_embedding": FACE_EMBEDDING, "plate_number": "ABC 123"},
        )

    assert response.status_code == 422
    assert pointers(response.json()) == ["#/face_embedding", "#/plate_number"]
    assert FACE_EMBEDDING not in response.text
    assert "ABC 123" not in response.text
```
The code, in `services/ingest-api/src/ingest_api/app.py` (only the new parts; your probes stay as they are):
```python
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from ingest_api.events import CameraDetection


def problem(status: int, title: str, **extensions: Any) -> JSONResponse:
    """A new RFC 9457 problem-details response, built for each request."""
    return JSONResponse(
        status_code=status,
        media_type="application/problem+json",
        content={"type": "about:blank", "title": title, "status": status, **extensions},
    )


def create_app(readiness_checks: Sequence[ReadinessCheck]) -> FastAPI:
    app = FastAPI(title="Ingest API")

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, exc: RequestValidationError) -> JSONResponse:
        errors = [
            {
                "pointer": "#/" + "/".join(str(part) for part in error["loc"][1:]),
                "reason": error["type"],
            }
            for error in exc.errors()
        ]
        return problem(422, "Unprocessable Content", detail="The event is not valid.", errors=errors)

    @app.post("/events", status_code=202)
    async def accept_event(detection: CameraDetection) -> dict[str, str]:
        return {"event_id": str(detection.event_id)}

    ...  # /livez and /readyz as before; /readyz can use problem(503, "Service Unavailable")
    return app
```
The contract, at the TODO in `docs/contracts/openapi.yaml`:
```yaml
  /events:
    post:
      summary: Accept one camera detection for processing.
      operationId: acceptEvent
      requestBody:
        required: true
        content:
          application/json:
            schema: { $ref: "./schemas/camera-detection.v1.json" }
      responses:
        "202":
          description: Accepted for processing. Nothing is stored or published yet.
        "422":
          description: The detection is invalid. Each error points to a field; no value is echoed.
          content:
            application/problem+json:
              schema: { $ref: "#/components/schemas/ValidationProblem" }
```

## Line by line
- `@app.exception_handler(RequestValidationError)`: from now on, **every** route's invalid input goes through this one function. It's the single place where "never echo values" is enforced.
- `exc.errors()`: the same list Pydantic gave you in the drill, with `loc` starting with `"body"` (FastAPI adds where the data came from: `body`, `query`, `path`…).
- `error["loc"][1:]`: drop `"body"`. `str(part)` because a position in a list is an `int`. `"#/" + "/".join(...)` makes a JSON Pointer as a URI fragment, the form RFC 9457 §3.2 uses.
- `"reason": error["type"]`: a fixed code (`extra_forbidden`, `less_than_equal`). **Never** `error["input"]` (the value) and not `error["msg"]`, because some messages quote part of the input.
- `problem(...)`: builds a new response each time, so no request can change what another request receives. It also fixes the shared `ERROR_RESPONSE` from the Day 002 review.
- `title="Unprocessable Content"`: the name RFC 9110 gives 422 (older texts say "Unprocessable Entity").
- `@app.post("/events", status_code=202)`: the parameter's type, `CameraDetection`, tells FastAPI to read and validate the JSON body. Your function only runs for valid detections.
- `return {"event_id": ...}`: small and safe; the camera can match the answer to what it sent.

## Why this way
| Choice | Alternative | Trade-off |
|---|---|---|
| One global exception handler | `try/except ValidationError` inside the route | the route would never see invalid bodies: FastAPI validates **before** calling it. The handler is the only place that works, and it covers future routes for free. |
| `422` | `400 Bad Request` | both are used. 422 says "I understood the JSON, but its content breaks the rules"; 400 fits JSON that can't be parsed at all. FastAPI and RFC 9457's own example use 422. |
| `errors` with `pointer` + `reason` | FastAPI's default `{"detail": [...]}` | the default copies `input` (identity data) and isn't problem details. |
| `reason` = error `type` | `msg` (human text) | `msg` is friendlier, but it can quote input and changes between versions. A stable code is safe, and a producer's contract test can assert it. |
| `202` | `201 Created`, `200 OK` | nothing is created at a URL yet, and processing happens later (Kafka in Phase 1). `202` tells the truth. |

**Industry terms:** *global error handling*, *error contract*, *information exposure through an error message* (CWE-209), *mass assignment* (OWASP API3:2023), *JSON Pointer* (RFC 6901).

## Common mistakes, and what catches them
- **The handler is defined outside `create_app`.** There's no `app` there, or it's registered on a different app. `test_problem_details_have_the_standard_members` fails with a `KeyError`.
- **`"pointer": "#/body/face_embedding"`.** Forgot `[1:]`. The pointer assertions show the extra `body`.
- **Copying `error` into the response** (`errors = exc.errors()`). The `input` comes back. `FACE_EMBEDDING not in response.text` fails: that's the privacy test doing its job.
- **`media_type` left as `application/json`.** The content-type assertion fails.
- **Writing the handler before your own test.** Then `test_two_unknown_fields_are_both_named` is green on its first run, and you can't tell whether it tests anything. Yesterday's lesson, again.

## Check yourself
1. Why can't the route itself catch the validation error?
2. A body that isn't JSON at all (`"not json"`): what `loc` does FastAPI give, and what pointer does your handler produce? Is that useful to a camera developer?
3. Tomorrow the same handler writes a warning log. What must that log contain, and what must it never contain?
