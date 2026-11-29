# Guide for Challenge A: the camera detection event, one tiny step at a time

Level 1 (guided). Same rules as Day 001: one idea per step, an example on a *different* problem, then your turn and a check. Commit at every green step with `lab save "…"`. Open hints one at a time. Stuck for 10 minutes? Ask Claude or Codex: *"explain step N of day-002 guide-a, don't give me the code"*.

Time: about 22 minutes at your pace, after drill A (8 min).

**Fast path** (read the full steps only when you need them):
1. Drill A first (`drill-a.md`): the liveness fix.
2. `cp challenges/day-002/starter/services/ingest-api/tests/test_events.py services/ingest-api/tests/`, then `lab test a events`: red (no module).
3. Create `ingest_api/events.py` with a Pydantic `CameraDetection`: 4 fields with constraints, `extra="forbid"`, `frozen=True`. Run `lab test a events` → 6 passed.
4. Add the time-zone scenario to the spec, then its test (red), then the fix (green) → 7 passed. Run `lab check a`.
5. Generate `docs/contracts/schemas/camera-detection.v1.json`, then run `lab finish`.

---

## Step 1: Read the spec, and add one scenario (3 min)

Open `openspec/changes/add-camera-detection-event/specs/event-schema/spec.md`. It describes the first **event** of Watchful: one thing a camera saw at one moment. In journey J2, the back-door camera sees a person at 02:14. That's one `CameraDetection`.

**Your turn:** replace the TODO comment with the scenario **"a timestamp without a time zone is rejected"**, in the same GIVEN / WHEN / THEN shape as the others. Why it matters: Maya's cameras may run on different clocks and zones. A time like `02:14:05` without an offset (`-06:00`) can't be placed on one timeline, and the incident timeline (F5) would put events in the wrong order.

**Check:** `openspec validate add-camera-detection-event --strict` → it reports the change as valid, with no errors.

---

## Step 2: See red (2 min)

```bash
cp challenges/day-002/starter/services/ingest-api/tests/test_events.py services/ingest-api/tests/
lab test a events
```
Read the test file now. Notice:
- `VALID_DETECTION` is a `dict`: the JSON a camera sends, already parsed.
- `CameraDetection.model_validate(...)` turns that dict into a checked object, or raises `ValidationError`.
- `@pytest.mark.parametrize` runs one test function several times with different values. Three identity attributes give three tests.

**Expected:** `ModuleNotFoundError: No module named 'ingest_api.events'`. That's the right red.
**Commit:** `lab save "failing tests for the camera detection event"`

---

## Step 3: A model with typed fields (5 min)

**Idea: a Pydantic model** is a class whose fields have types. When you give it data, it **validates** the data: it converts what it can (the string `"6f1c…"` becomes a `UUID`, and `"2026-11-30T02:14:05-06:00"` becomes a `datetime`), and it refuses what it can't. It's the guard at the door of the service: bad data never gets further in.

**Example (a different problem: a pizza order):**
```python
from typing import Literal
from uuid import UUID

from pydantic import BaseModel


class PizzaOrder(BaseModel):
    order_id: UUID
    size: Literal["small", "medium", "large"]   # only these three words
    toppings: int


order = PizzaOrder.model_validate({"order_id": "…a uuid…", "size": "large", "toppings": 2})
```
- `Literal["small", "medium", "large"]` allows only those exact strings, like the union type you used in TypeScript yesterday.
- `model_validate` takes a dict and gives back a `PizzaOrder`, or raises `ValidationError`.

**Your turn:** create `services/ingest-api/src/ingest_api/events.py` with a `CameraDetection` model and the five fields from the spec: `event_id`, `camera_id`, `label`, `confidence` and `observed_at`. For now, use plain types (`float` for confidence and `datetime` for the time).

**Check:** `lab test a events` → `test_a_valid_detection_is_accepted` passes. The others still fail. That's progress.

<details><summary>Hint: imports</summary><code>from datetime import datetime</code>, <code>from typing import Literal</code>, <code>from uuid import UUID</code>, <code>from pydantic import BaseModel</code>.</details>

---

## Step 4: Constraints on values (4 min)

**Idea: field constraints.** A type says *what kind* of value; a **constraint** says *which values* are allowed. `Field(ge=…, le=…)` means "greater than or equal to" and "less than or equal to".

**Example:**
```python
from pydantic import Field

class PizzaOrder(BaseModel):
    toppings: int = Field(ge=0, le=10)          # 0 to 10, inclusive
    note: str = Field(max_length=200)           # strings can have length limits
```

**Your turn:** make `confidence` accept only 0 to 1, inclusive. While you're there, give `camera_id` a minimum length of 1 and a sensible maximum, such as 64. An empty or huge id is never valid, and length limits are part of input validation (OWASP API Top 10: unrestricted resource consumption).

**Check:** `lab test a events` → the two confidence tests pass. **Commit:** `lab save "detection confidence is between 0 and 1"`

---

## Step 5: Privacy by design, with one setting (4 min)

**Idea: model configuration.** By default, Pydantic **ignores** fields it doesn't know: `{"plate_number": "ABC123"}` would be silently dropped. That sounds safe, but nobody would notice a producer sending identity data. `extra="forbid"` makes unknown fields an **error** instead, so the producer finds out at once, in its contract tests.

`frozen=True` makes the object read-only after it's created. An event records something that already happened, so it should never change.

**Example:**
```python
from pydantic import BaseModel, ConfigDict

class PizzaOrder(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    ...
```

**Your turn:** add the same configuration to `CameraDetection`.

**Check:** `lab test a events` → **6 passed**. **Commit:** `lab save "detections refuse identity attributes"`

<details><summary>Hint: still failing on <code>extra_forbidden</code>?</summary>Check the spelling: it's <code>model_config</code> (not <code>config</code>), and the value is <code>"forbid"</code>, not <code>"forbidden"</code>.</details>

---

## Step 6: Your scenario, test-first (4 min)

**Your turn:** at the TODO at the end of `test_events.py`, write **`test_a_timestamp_without_a_time_zone_is_rejected`**: the valid detection with `observed_at` set to `"2026-11-30T02:14:05"` (no offset) must raise `ValidationError`. Copy the shape of the confidence test.

**Check (red):** `lab test a events` → **1 failed**. A plain `datetime` happily accepts a time without a zone. **Commit:** `lab save "failing test: timestamps need a time zone"`

Now look in the Pydantic docs (link below) for a datetime type that **requires** a time zone, and use it for `observed_at`.

**Check (green):** `lab test a events` → **7 passed**. Then `lab check a` → ruff and mypy are clean. **Commit:** `lab save "timestamps need a time zone"`

<details><summary>Hint 1</summary>Pydantic has special datetime types: one requires a time zone, and one forbids it. Search the "Datetimes" page for "aware".</details>
<details><summary>Hint 2</summary>It's imported from <code>pydantic</code>, and it replaces <code>datetime</code> as the type of <code>observed_at</code>.</details>

---

## Step 7: Docs, the contract (2 min)

The model can describe itself as a **JSON Schema**, the standard shared format that other services (the TypeScript gateway, the camera simulator) can read without Python.
```bash
uv run --package ingest-api python -c "import json; from ingest_api.events import CameraDetection; print(json.dumps(CameraDetection.model_json_schema(), indent=2))" > docs/contracts/schemas/camera-detection.v1.json
```
Open the file. Find `"additionalProperties": false`: that's your privacy rule, now visible to every consumer.

**Commit:** `lab save "camera detection JSON Schema v1"`. You're done with A.

---

## Glossary
- **Validation:** checking data against rules before using it.
- **Schema:** the description of a data shape: fields, types and rules.
- **Constraint:** a rule on allowed values (a range or a length).
- **Regression test:** a test that keeps a fixed bug from coming back.
- **Spy:** a fake that records how it was called.
- **Time-zone-aware datetime:** a time with an offset from UTC, such as `-06:00` for Alberta.

## Learn more
- [Pydantic: models](https://docs.pydantic.dev/latest/concepts/models/) · [fields and constraints](https://docs.pydantic.dev/latest/concepts/fields/) · [configuration (`extra`, `frozen`)](https://docs.pydantic.dev/latest/api/config/) · [standard library types, including datetimes](https://docs.pydantic.dev/latest/api/standard_library_types/)
- [pytest: parametrize](https://docs.pytest.org/en/stable/how-to/parametrize.html)
- [JSON Schema: getting started](https://json-schema.org/learn/getting-started-step-by-step)
