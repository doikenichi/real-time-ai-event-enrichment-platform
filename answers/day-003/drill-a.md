# Answer sheet: Day 003, drill A (make the green tests prove the rules)

> Verified? **Yes, for the events tests:** this exact test file and model were run in the mentor's sandbox with Pydantic 2.13 on Python 3.13. Before the fix: `4 failed` (the time-zone test and the three labels, each `DID NOT RAISE`). After: `10 passed`. The health tests weren't run there (FastAPI isn't installable); run `lab test a` → 15 passed.

## The answer
The spec, in `openspec/changes/add-camera-detection-event/specs/event-schema/spec.md`, under the first requirement:
```markdown
#### Scenario: a timestamp without a time zone is rejected
- **GIVEN** a detection observed at `2026-11-30T02:14:05`, with no offset from UTC
- **WHEN** the detection is validated
- **THEN** it is rejected, and the reason is that the time zone is missing (`timezone_aware`)

#### Scenario: an unknown label is rejected
- **GIVEN** a detection labelled `banana`
- **WHEN** the detection is validated
- **THEN** it is rejected, and the reason is that the label isn't one of the four allowed (`literal_error`)
```
The tests, in `services/ingest-api/tests/test_events.py`:
```python
def test_a_timestamp_without_a_time_zone_is_rejected() -> None:
    with pytest.raises(ValidationError) as error:
        CameraDetection.model_validate(
            {**VALID_DETECTION, "observed_at": "2026-11-30T02:14:05"}
        )

    assert error.value.errors()[0]["type"] == "timezone_aware"


@pytest.mark.parametrize("label", ["banana", "Person", ""])
def test_an_unknown_label_is_rejected(label: str) -> None:
    with pytest.raises(ValidationError) as error:
        CameraDetection.model_validate({**VALID_DETECTION, "label": label})

    assert error.value.errors()[0]["type"] == "literal_error"
```
The model, in `services/ingest-api/src/ingest_api/events.py`:
```python
from typing import Literal
from uuid import UUID

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field


class CameraDetection(BaseModel):
    """One thing a camera saw at one moment (journey J2). Holds no identity data (ADR-0007)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    event_id: UUID
    camera_id: str = Field(min_length=1, max_length=64)   # the stretch
    label: Literal["person", "vehicle", "animal", "package"]
    confidence: float = Field(ge=0, le=1)
    observed_at: AwareDatetime
```

## Line by line
- `"observed_at"` with no space: the test now sends the field the model **knows**, so the only thing that can reject it is the time-zone rule.
- `as error` and `errors()[0]["type"] == "timezone_aware"`: the test names the **reason**. With yesterday's typo, the reason would be `extra_forbidden`, and this line would fail. The typo can't hide any more.
- `@pytest.mark.parametrize("label", [...])`: one function, three tests. `"banana"` is a word that isn't a label; `"Person"` checks that matching is case-sensitive (a camera that sends `Person` has a bug worth finding); `""` is the empty edge.
- `ConfigDict(...)`: the documented, typed form. A typo like `extra="forbidden"` is now a mypy error, instead of a silent default.
- `Literal["person", "vehicle", "animal", "package"]`: only these four exact strings. In the JSON Schema it becomes `"enum": [...]`, so the TypeScript side can read the same rule.
- `AwareDatetime`: a `datetime` that must carry an offset (`-06:00`, `Z`). `NaiveDatetime` is its opposite.

## Why this way
| Choice | Alternative | Trade-off |
|---|---|---|
| `AwareDatetime` | a plain `datetime` plus a validator that checks `tzinfo` | same result, more code. Use the type when it exists. |
| Reject naive times | assume UTC (or Alberta time) for them | "assume" hides a camera's wrong clock setting. On one timeline (F5), a 6-hour error reorders incidents. Rejecting tells the producer at once. |
| `Literal` | a Python `Enum` class | an `Enum` gives a named type you can import elsewhere (useful when the incident correlator arrives). `Literal` is lighter for now. Both give `enum` in the JSON Schema. |
| Assert `errors()[0]["type"]` | `pytest.raises(ValidationError, match="timezone")` | `match` checks the message text, which changes between Pydantic versions. The `type` is a stable code. |

**Industry terms:** *test oracle* (what decides pass or fail: here, the reason), *false negative test* (a test that passes although the behaviour is wrong), *mutation testing* (changing `AwareDatetime` back to `datetime` should make a test fail: now it does).

## Common mistakes, and what catches them
- **The key still has the space.** The red says `extra_forbidden` instead of `DID NOT RAISE`. Retype the key.
- **Fixing the model before seeing red.** The commit history then shows green-only steps again. The red commit is the evidence.
- **`label: str = Field(min_length=1)` instead of `Literal`.** `"banana"` still passes. The parametrized test catches it.
- **Adding a length rule to `label`.** The empty label's reason becomes `string_too_short` and the `literal_error` assertion fails. The `Literal` alone covers it.
- **Forgetting to regenerate the JSON Schema.** The contract then says `label` is any string, and consumers trust the contract, not your code.

## Check yourself
1. Why does asserting the reason make a typo in the key impossible to miss?
2. `"2026-11-30T08:14:05Z"` and `"2026-11-30T02:14:05-06:00"`: are they the same moment? Does `AwareDatetime` accept both?
3. Why might a real team still *log* how many naive timestamps each camera sends, after rejecting them?
