# Answer sheet: Day 006, challenge A (the 202 answer names the detection's own event id)

> Verified? **Partly.** FastAPI isn't installable in the mentor's sandbox (no package network), so the route below wasn't run. The model it returns was (drill A). FastAPI's documented behaviour (the return type is the response model; validated, serialized, filtered, documented) is from its "Response Model, Return Type" page. Run `lab test a` → all passed, and `lab check a`.

## The answer
The spec scenario (your refinement):
```markdown
#### Scenario: each detection gets its own event id back
- **GIVEN** a detection from the driveway camera with event id `0b7e5d2a-3c1f-4e8a-9a6d-5f2c8b1e7d40`
- **WHEN** it is sent to `POST /events`
- **THEN** the service answers `202`
- **AND** the body is exactly `{"event_id": "0b7e5d2a-3c1f-4e8a-9a6d-5f2c8b1e7d40"}`
```
The test, in `services/ingest-api/tests/test_events_api.py`:
```python
OTHER_EVENT_ID = "0b7e5d2a-3c1f-4e8a-9a6d-5f2c8b1e7d40"


@pytest.mark.asyncio
async def test_each_detection_gets_its_own_event_id_back() -> None:
    async with client() as http:
        response = await http.post(
            "/events", json={**VALID_DETECTION, "event_id": OTHER_EVENT_ID}
        )

    assert response.status_code == 202
    assert response.json() == {"event_id": OTHER_EVENT_ID}
```
The route, in `services/ingest-api/src/ingest_api/app.py`:
```python
from ingest_api.events import CameraDetection, EventAccepted

    @app.post("/events", status_code=202)
    async def event_create(event: CameraDetection) -> EventAccepted:
        """Accept a detection for processing, and name it in the answer."""
        return EventAccepted(event_id=event.event_id)
```
The contract, in `docs/contracts/openapi.yaml`:
```yaml
        "202":
          description: the detection was accepted for processing
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/EventAccepted"
# …and under components → schemas:
    EventAccepted:
      type: object
      additionalProperties: false
      required: [event_id]
      properties:
        event_id:
          type: string
          format: uuid
```

## Line by line
- `@app.post("/events", status_code=202)`: the status is a fact about the route, so it stays in the decorator.
- `-> EventAccepted`: FastAPI reads the return annotation and uses it as the **response model**: it validates what you return, serializes it to JSON (a `UUID` becomes text), keeps only declared fields, and adds the schema to `/openapi.json`.
- `return EventAccepted(event_id=event.event_id)`: the id comes from the validated detection, never from a literal. Both tests pass only if that's true.
- No `JSONResponse`: building one by hand bypasses the response model, which is how `"event_id "` (with a space) shipped.
- The test's `OTHER_EVENT_ID` is a module constant, like `FACE_EMBEDDING`: a name says what it is.

## Why this way
- **Alternatives:** `response_model=EventAccepted` in the decorator does the same, and is what you use when the function returns something else (a dict, an ORM row). With a function that returns the model itself, the return type is simpler and mypy checks it too.
- **202, not 201:** the detection isn't stored yet (Phase 1 sends it to Kafka). RFC 9110: 202 means accepted for processing; the body tells the client what to track.
- **Idempotency:** the client chose the id, so a retried POST carries the same id. In Phase 1, `ingest-api` will remember ids and answer a repeat with the same 202 without publishing twice (the IETF `Idempotency-Key` draft generalises this to any request).

## Common mistakes
- `return {"event_id": event.event_id}` with `-> EventAccepted`: mypy refuses it (a dict isn't the model). At runtime FastAPI would still validate it, but the type says one thing and the code another.
- Keeping `-> JSONResponse` and returning the model: mypy error, and if the annotation is `JSONResponse` FastAPI skips the response model.
- Asserting only `response.json()["event_id"] == …`: an extra or misspelled member would pass. `==` on the whole body is the contract.
- Using the same id in both tests: the second test proves nothing.

## Check yourself
1. Which of the two tests would catch a route that returns `EventAccepted(event_id=UUID("6f1c…"))` (hard-coded)?
2. What three things does FastAPI do with a route's return type?
3. Why is the camera's own `event_id` more useful to Dev than an id the server makes up?
