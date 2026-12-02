# Practice drill A: test both sides of the line (≈11 min at your pace)

The warm-up for Challenge A is a real fix to the product, from yesterday's review (`challenges/day-003/REVIEW.md`, drill A, issue 1). `CameraDetection.label` lists the wrong four words, so a `vehicle` or a `package` is refused, and every test is still green. Today you write the test that was missing, see it fail, and fix the list. Challenge A and the exploratory session both send detections through this model, so they need the right labels.

**Concepts (all review, no new ones):** `pytest.mark.parametrize`, `Literal`, red → green, and one idea from QA you already know by name: **equivalence partitioning**, now applied to a short list.
**Start the timer first** (after the warm-up): `lab start 004`, then keep `lab watch a` open in a second terminal.
**Answer sheet:** `lab answer drill-a`, after you've tried.

**Fast path:**
1. Read the new scenario in `openspec/changes/accept-every-detection-label/specs/event-schema/spec.md`; validate it.
2. In `services/ingest-api/tests/test_events.py`, write `test_every_label_in_the_spec_is_accepted`, parametrized over the spec's four labels → `lab test a every_label`: **3 failed, 1 passed**. `lab save`.
3. Fix the `Literal` in `services/ingest-api/src/ingest_api/events.py` → **4 passed**. `lab save`.
4. Regenerate the JSON Schema, archive the change, `lab save`.

## 1. Spec first (1 min)
Open `openspec/changes/accept-every-detection-label/specs/event-schema/spec.md`. It repeats the whole "Camera detection event" requirement (that's how OpenSpec changes an existing requirement: `MODIFIED`), with one new scenario: **"every label in the spec is accepted"**. Read the requirement's first sentence: it names the four labels. Those four words, and only those, are the source of truth for the next steps.

**Check:** `openspec validate accept-every-detection-label --strict` → `Change 'accept-every-detection-label' is valid`.

## 2. The idea: two sides of a line (2 min, reading)
A rule with a short list of allowed values splits every possible input into two groups: **allowed** and **refused**. A test from only one group proves half the rule. QA calls the groups **equivalence classes**, and picking tests from each one **equivalence partitioning**.

Yesterday's tests took three words from the *refused* group (`banana`, `Person`, `""`), and only `person` from the *allowed* group. A list that's wrong on the allowed side passes them all.

An example on a different problem: a parking machine that takes only `"coin"`, `"card"` and `"phone"`.
```python
@pytest.mark.parametrize("method", ["coin", "card", "phone"])   # every allowed value
def test_every_payment_method_is_accepted(method: str) -> None:
    ticket = pay(method=method)                                  # must not raise
    assert ticket.method == method                               # and keeps the value

@pytest.mark.parametrize("method", ["cash", "Coin", ""])         # some refused values
def test_an_unknown_payment_method_is_refused(method: str) -> None:
    with pytest.raises(ValueError):
        pay(method=method)
```
When the list is short (3 or 4 values), test **every** allowed value: it's cheap, and it pins the whole list. When it's long (200 country codes), test a few from each class, plus the edges.

## 3. Your turn: red (3 min)
In `services/ingest-api/tests/test_events.py`, under `test_a_valid_detection_is_accepted`, write **`test_every_label_in_the_spec_is_accepted`**:
- parametrize it over the **four labels in the spec's requirement** (step 1), not over the ones in `events.py`
- build a detection with `CameraDetection.model_validate({**VALID_DETECTION, "label": label})`
- assert that the detection's `label` is the one you sent

**Check:** `lab test a every_label`. **Expected:** `3 failed, 1 passed`. Each failure is a `ValidationError` with `literal_error` for `vehicle`, `animal` or `package`; `person` passes. That's the bug, visible at last.
**Commit:** `lab save "failing test: every label in the spec is accepted"`

<details><summary>Hint: I see 4 passed</summary>Then your list came from <code>events.py</code>, not from the spec. Open the spec's requirement and copy the four words from there.</details>

## 4. Green (2 min)
In `services/ingest-api/src/ingest_api/events.py`, make the `Literal` list exactly the spec's four labels, in the spec's order.

**Check:** `lab test a label` → **7 passed** (your 4, plus the 3 unknown labels). `lab test a` → **24 passed** (it was 20). `lab check a` → clean.
**Commit:** `lab save "labels are the four in the spec"`

<details><summary>Hint: an "unknown label" test fails now</summary>Read which value failed. If it's <code>""</code> or <code>"Person"</code>, your <code>Literal</code> contains it by mistake (a typo or a capital letter).</details>

## 5. The contract, and close the change (3 min)
The JSON Schema is generated from the model, so regenerate it (same command as Day 003):
```bash
uv run --package ingest-api python -c "import json; from ingest_api.events import CameraDetection; print(json.dumps(CameraDetection.model_json_schema(), indent=2))" > docs/contracts/schemas/camera-detection.v1.json
git diff docs/contracts/schemas/camera-detection.v1.json
```
**Check:** the diff shows the `enum` changing to `person`, `vehicle`, `animal`, `package`, and nothing else. Then:
```bash
openspec validate accept-every-detection-label --strict && openspec archive accept-every-detection-label -y
```
**Commit:** `lab save "camera detection schema v1: the four labels"`

**Stretch (optional, 2 min):** `openspec archive accept-camera-detections -y`, if `openspec list` still shows it (Day 003 is merged), and delete the leftover TODO comment in its spec first.
