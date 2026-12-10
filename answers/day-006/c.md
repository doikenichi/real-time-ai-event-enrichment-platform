# Answer sheet: Day 006, challenge C (your session's bug #1 as an issue and a regression test)

> Verified? **Yes, for the tests and the model.** The starter tests plus the answer were run with Pydantic 2.13 and pytest 9.1 on Python 3.13: the refused side failed with `Failed: DID NOT RAISE ValidationError`, then **4 passed** after the fix, and all 20 tests in `test_events.py` and the drill passed. The regenerated schema shows `"maxLength": 64` and `"minLength": 1`. Run `lab test a camera_id` → 4 passed.

## The answer
The issue (an example):
> **A camera id of any length is accepted**
> **Steps:** in the Day 004 `explore.py` session, `POST /events` with a valid detection whose `camera_id` is `"a" * 10_000`.
> **Expected:** refused with `422`: camera ids should have a maximum length. **Actual:** `202`.
> **Why it matters:** the id goes into log lines, Kafka keys and rows (OWASP API4, unrestricted resource consumption). An empty id is accepted too.
> **Found in:** `docs/testing/exploratory/sessions/day-004.md`, bug #1.

The spec scenario (your refinement):
```markdown
#### Scenario: an empty camera id is refused
- **GIVEN** a detection whose camera id is empty (0 characters)
- **WHEN** the detection is validated
- **THEN** it is rejected, with error reason "string_too_short"
```
The test, in `services/ingest-api/tests/test_events.py`:
```python
@pytest.mark.parametrize(
    ("length", "reason"), [(0, "string_too_short"), (65, "string_too_long")]
)
def test_a_camera_id_outside_1_to_64_characters_is_refused(
    length: int, reason: str
) -> None:
    with pytest.raises(ValidationError) as error:
        CameraDetection.model_validate(
            {**VALID_DETECTION, "camera_id": "c" * length}
        )

    assert error.value.errors()[0]["type"] == reason
```
The fix, in `services/ingest-api/src/ingest_api/events.py`:
```python
    camera_id: str = Field(min_length=1, max_length=64)
```

## Line by line
- `("length", "reason")` and a list of pairs: one test per pair, and pytest names them `[0-string_too_short]` and `[65-string_too_long]`, so a failure says which edge broke.
- `"c" * length`: builds the exact length; `"c" * 0` is `""`.
- `errors()[0]["type"] == reason`: each edge has its own reason. A test that only checks "some error" would pass if the label were wrong instead.
- `Field(min_length=1, max_length=64)`: both ends inclusive, like your `>=` / `<=` in drill B. Pydantic writes them into the JSON Schema as `minLength` / `maxLength`.

## Why this way
- **Boundary values:** 1 and 64 (last inside), 0 and 65 (first outside). Testing 10,000 would also fail before the fix, but it can't tell `max_length=64` from `max_length=9999`.
- **Alternatives:** `Annotated[str, StringConstraints(min_length=1, max_length=64)]` is the same rule as a reusable type (useful when `zone_id` and `door_id` need it too). `constr(...)` is older and discouraged.
- **Regression test first:** the test is written against the bug, fails, and then the fix makes it pass. Now the bug can't return unnoticed. The issue links the people side (what, why, who found it) to the code side (the test name).
- **Compatibility (DDIA ch. 5):** tightening a schema can refuse data that producers already send. Safe here (no producers yet); from Phase 1, Schema Registry's compatibility check makes this a deliberate, versioned decision.

## Common mistakes
- `max_length=65` (off by one): the 65 case passes, so the test fails: boundary tests catch it.
- Testing only the refused side: a typo like `min_length=10` would refuse `"back-door"` and break Day 002's tests, but a one-character id would go untested.
- Forgetting to regenerate `camera-detection.v1.json`: the contract and the code disagree. A contract test (Phase 1) will catch it automatically.
- Writing the issue as "long string bug": nobody else can reproduce that.

## Check yourself
1. Why are 0 and 65 better test values than 10,000?
2. Which reason does Pydantic give for an empty `camera_id`, and why is "empty" a separate scenario?
3. When would tightening this field be a breaking change, and what would you do then?
