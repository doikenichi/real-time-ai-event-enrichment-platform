# Answer sheet: Day 006, drill A (the 202 answer, as a type)

> Verified? **Yes, for the model.** The starter test plus the answer below were run with Pydantic 2.13 and pytest 9.1 on Python 3.13 in the mentor's sandbox: red with `ImportError: cannot import name 'EventAccepted'`, then **2 passed**. Run `lab test a accepted_answer` → 2 passed, and `lab check a` (ruff and mypy weren't run here).

## The answer
`services/ingest-api/src/ingest_api/events.py`, under `CameraDetection`:
```python
class EventAccepted(BaseModel):
    """The 202 answer: which detection was accepted."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    event_id: UUID
```
`services/ingest-api/tests/test_event_accepted.py`, at the TODO:
```python
def test_the_accepted_answer_has_no_other_members() -> None:
    with pytest.raises(ValidationError) as error:
        EventAccepted.model_validate(
            {"event_id": BACK_DOOR_EVENT_ID, "camera_id": "back-door"}
        )

    assert error.value.errors()[0]["type"] == "extra_forbidden"
```

## Line by line
- `class EventAccepted(BaseModel)`: a second model in the same module, because it belongs to the same event: the detection and its receipt.
- `model_config = ConfigDict(extra="forbid", frozen=True)`: the same promise as `CameraDetection`. `extra="forbid"` refuses unknown members; `frozen=True` means an answer can't be changed after it's built.
- `event_id: UUID`: the same type as `CameraDetection.event_id`, so the route can pass the id straight through, with no conversion.
- In the test, `model_validate({...})` builds from a dict, as FastAPI does with JSON. (`EventAccepted(event_id=…, camera_id=…)` works too, but mypy flags the unknown keyword: the dict form keeps the type checker quiet.)
- `errors()[0]["type"] == "extra_forbidden"`: the reason, not just "some error". A test that only says `pytest.raises(ValidationError)` would also pass if the id were invalid.

## Why this way
- **A type before the route.** The route's fix becomes "return this model". The model can be tested in milliseconds, without an app or HTTP.
- **`mode="json"` in the test** compares what goes on the wire (text) rather than Python objects (`UUID('…')`), which is what a client sees. Alternatives: `model_dump_json()` gives a JSON *string* (compare with `json.loads`), and plain `model_dump()` keeps the `UUID` object.
- **Industry terms:** DTO (data transfer object), wire format, serialization. In TypeScript the same idea is a zod schema plus `z.infer` for the type.

## Common mistakes
- `event_id: str`: the test would pass, but the route would then need `str(event.event_id)`, and any text would be a valid id. Caught by mypy in challenge A, or by a review.
- Forgetting `extra="forbid"`: the "no other members" test fails with `DID NOT RAISE`. That's the point of writing it.
- Comparing `model_dump()` (no mode) with the text id: `UUID('6f1c…') != '6f1c…'`.

## Check yourself
1. What would `model_dump()` (no mode) return for `event_id`, and why does the test avoid it?
2. Which test would fail if someone removed `extra="forbid"`? Which if someone changed `event_id` to `str`?
3. Why is the second test "the other side" of the same rule?
