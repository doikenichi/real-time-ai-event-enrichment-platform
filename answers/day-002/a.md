# Answer sheet: Day 002, Challenge A (`CameraDetection`)

> Verified: the model below and all 7 tests (the 6 starter tests plus the time-zone test) passed with Pydantic 2.13 on Python 3.13 in the mentor's sandbox. Pydantic 2.14 on 3.15 behaves the same for these features. Run `lab test a events` to confirm.

## The answer
`services/ingest-api/src/ingest_api/events.py`:
```python
"""Event schema v1 for the surveillance domain (ADR-0007: no identity attributes)."""

from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

DetectionLabel = Literal["person", "vehicle", "animal", "package"]


class CameraDetection(BaseModel):
    """One thing a camera saw, at one moment. It says what, never who."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    event_id: UUID
    camera_id: str = Field(min_length=1, max_length=64)
    label: DetectionLabel
    confidence: float = Field(ge=0.0, le=1.0)
    observed_at: AwareDatetime
```
The time-zone test:
```python
def test_a_timestamp_without_a_time_zone_is_rejected() -> None:
    with pytest.raises(ValidationError) as error:
        CameraDetection.model_validate({**VALID_DETECTION, "observed_at": "2026-11-30T02:14:05"})

    assert error.value.errors()[0]["type"] == "timezone_aware"
```
The spec scenario:
```markdown
#### Scenario: a timestamp without a time zone is rejected
- **GIVEN** a detection whose `observed_at` is `2026-11-30T02:14:05`, with no UTC offset
- **WHEN** the detection is validated
- **THEN** it is rejected, because the time can't be placed on one timeline
```

## Line by line
- `DetectionLabel = Literal[...]`: a named set of allowed words. It's reused later by `Incident` and by the simulator.
- `model_config = ConfigDict(extra="forbid", frozen=True)`: unknown fields are an error, not silently dropped, and the object can't be changed after it's created (an event is a fact about the past).
- `event_id: UUID`: the string from JSON is parsed into a real `UUID`. It becomes the **idempotency key** for duplicates in Phase 1.
- `camera_id: str = Field(min_length=1, max_length=64)`: no empty ids, and no megabyte-long ones (resource limits are part of input validation).
- `confidence: float = Field(ge=0.0, le=1.0)`: `ge` and `le` mean "greater (or less) than or **equal**", so 0 and 1 themselves are allowed.
- `observed_at: AwareDatetime`: a datetime that **must** have an offset. `NaiveDatetime` is the opposite.

## Why this way
| Choice | Alternative | Trade-off (industry terms) |
|---|---|---|
| `extra="forbid"` | `"ignore"` (the default), as a **tolerant reader** | ignoring unknown fields makes **schema evolution** easier (old consumers accept new fields), but it hides mistakes, and identity data could flow through unnoticed. Strict at the ingest boundary, tolerant further downstream, is a common split. |
| reject | strip known identity keys, then validate | ADR-0007 says "strip at ingestion". Stripping belongs in an **adapter** for third-party payloads (Frigate, F6), so that our own schema never needs to know those keys. Our own producers get a loud error instead. |
| a Pydantic model | a `@dataclass` plus hand-written checks | dataclasses don't validate or parse JSON. Pydantic also gives the JSON Schema for free. |
| `frozen=True` | mutable | an event that changes after the fact breaks deduplication and replays. |

## Common mistakes
- `model_config = {"extra": "forbidden"}`: the value is `"forbid"`. Pydantic raises an error at class creation.
- `confidence: float = Field(gt=0, lt=1)`: `gt` and `lt` exclude 0 and 1, but a confidence of exactly 1.0 is valid.
- `observed_at: datetime`: it accepts naive times, and the time-zone test catches it.
- Asserting only `pytest.raises(ValidationError)` in the privacy test: any error would pass. That's why the starter test checks `extra_forbidden`.

## Check yourself
1. What would happen to `face_embedding` with the default config, and why is that worse than an error?
2. Why is `event_id` a UUID rather than a counter?
3. Where in the platform should *stripping* happen, and why not here?
