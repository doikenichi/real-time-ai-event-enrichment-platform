# Practice drill A: the 202 answer, as a type (≈9 min at your pace)

The warm-up for Challenge A is a real, small piece of `ingest-api`: a Pydantic model, `EventAccepted`, that says exactly what the `202` answer holds. The challenge returns it from the route, so the route's fix becomes one line, and FastAPI can check the answer for you.

**Concepts:** serializing a model for the wire, `model_dump(mode="json")` (**new**), and `extra="forbid"` with "test both sides of a rule" (review from Day 002 and Day 004).
**Start the timer first** (after the warm-up and the B-fix): `lab start 006`, and keep `lab watch a` open in a second terminal.
**Answer sheet:** `lab answer drill-a`, after you've tried.

**Fast path:**
1. `bash challenges/day-006/setup.sh drill-a` → `lab test a accepted_answer` → an `ImportError` naming `EventAccepted`. `lab save "failing test: the accepted answer as a type"`.
2. Add `class EventAccepted(BaseModel)` to `services/ingest-api/src/ingest_api/events.py` → **1 passed**. `lab save`.
3. Write `test_the_accepted_answer_has_no_other_members` at the TODO → **2 passed**. `lab save`.

## 1. Red (2 min)
```bash
bash challenges/day-006/setup.sh drill-a
```
It adds `services/ingest-api/tests/test_event_accepted.py`. Read its one test. It builds an `EventAccepted` from a `UUID` and compares `model_dump(mode="json")` with a plain dict.

**The new idea: `mode="json"`.** A Pydantic model can hold Python objects JSON doesn't have: a `UUID`, a `datetime`. `model_dump()` gives a dict that still holds those objects. `model_dump(mode="json")` gives only what JSON has: text, numbers, `True`/`False`, `None`, lists and dicts. That's exactly what a client receives.

Example on a different problem (a library loan):
```python
from datetime import date
from pydantic import BaseModel

class Loan(BaseModel):
    book: str
    due: date

loan = Loan(book="Dune", due=date(2026, 12, 24))
loan.model_dump()             # {'book': 'Dune', 'due': datetime.date(2026, 12, 24)}
loan.model_dump(mode="json")  # {'book': 'Dune', 'due': '2026-12-24'}
```

**Check:** `lab test a accepted_answer` → `ImportError: cannot import name 'EventAccepted' from 'ingest_api.events'`. Red for the right reason: the class doesn't exist yet.
**Commit:** `lab save "failing test: the accepted answer as a type"`

## 2. Green (4 min)
**Goal:** in `services/ingest-api/src/ingest_api/events.py`, under `CameraDetection`, a model `EventAccepted` with one field, `event_id`, of the same type `CameraDetection` uses for its id. Copy `CameraDetection`'s `model_config` line too: an answer should also refuse members it doesn't define, and never change after it's built.

**Check:** `lab test a accepted_answer` → **1 passed**.
**Commit:** `lab save "drill: the accepted answer as a type"`

<details><summary>Hint: the test fails with <code>UUID('6f1c…') != '6f1c…'</code></summary>Is the test calling <code>model_dump(mode="json")</code>? Don't change the test: this failure means the comparison was made with Python objects. Look at the field's type instead: is it <code>UUID</code>, like <code>CameraDetection.event_id</code>?</details>

## 3. The other side (3 min)
A test that only shows the right answer is accepted proves half the rule. The model also promises that **nothing else** can be in the answer (that's what would have stopped `"event_id "` with a space).

**Your turn:** at the TODO, write `test_the_accepted_answer_has_no_other_members`: build an `EventAccepted` from a dict with the event id **and** a `camera_id`, with `EventAccepted.model_validate({...})`, and assert it's refused with the reason `extra_forbidden`. You've written this shape before: `test_identity_attributes_are_rejected` in `services/ingest-api/tests/test_events.py`.

**Check:** `lab test a accepted_answer` → **2 passed**.
Was it ever red? It passes at once, because step 2 already copied `extra="forbid"`. To see it fail for the right reason, delete `extra="forbid"` for a moment: the test must fail with `DID NOT RAISE`. Put it back.
**Commit:** `lab save "drill: the accepted answer has no other members"`

**Done when:** `lab test a accepted_answer` → 2 passed, and `lab check a` is clean.
