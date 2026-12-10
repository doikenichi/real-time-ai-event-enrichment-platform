# Guide for Challenge C: your session's bug #1 becomes an issue and a regression test

Level 2 (supported). One new idea (string length constraints); the rest you've done. Commit at every red and green with `lab save "…"`. Stuck for 10 minutes? Open the next hint.

Time: about 14 minutes at your pace. All paths are written from the repo root.

**Fast path:**
1. Open a GitHub issue for bug #1; put its number in the bug table of `docs/testing/exploratory/sessions/day-004.md`.
2. Add the empty-camera-id scenario to `openspec/changes/limit-camera-id-length/specs/event-schema/spec.md`.
3. `bash challenges/day-006/setup.sh c`, then write `test_a_camera_id_outside_1_to_64_characters_is_refused` → `lab test a camera_id` → **2 failed, `DID NOT RAISE`**, 2 passed. `lab save`.
4. `camera_id` with a minimum and a maximum length in `services/ingest-api/src/ingest_api/events.py` → **4 passed**; regenerate the JSON Schema. `lab save`.

---

## Step 1: The issue (3 min)
**Goal:** a bug report someone else could act on without asking you. On GitHub, in this repo: **Issues → New issue**.
- **Title:** what's wrong, in one line (for example, *a camera id of any length is accepted*)
- **Steps:** what you sent (`POST /events` with a `camera_id` of 10,000 characters), and how (the Day 004 `explore.py` session)
- **Expected / actual:** what the spec should say, and what happened (`202`)
- **Why it matters:** one line (the review and the proposal's "Why" give you the words)
- **Found in:** a link to your session sheet

Then, in the bug table of `docs/testing/exploratory/sessions/day-004.md`, replace "long string" with `#<issue number>` in the Issue column, and put `test_a_camera_id_outside_1_to_64_characters_is_refused` in the Regression scenario column.
**Check:** the issue is open on GitHub, and the table row has its number.

---

## Step 2: Your spec refinement (2 min)
**Goal:** replace the TODO comment in `openspec/changes/limit-camera-id-length/specs/event-schema/spec.md` with the scenario for an **empty** camera id (0 characters). Its THEN names its reason, like the too-long scenario above it. Which reason? The proposal says the rule; the too-long scenario shows the naming pattern.
**Check:** `openspec validate limit-camera-id-length --strict` → valid.

---

## Step 3: Red (4 min)
```bash
bash challenges/day-006/setup.sh c
```
It appends the **accepted** side to `services/ingest-api/tests/test_events.py`: lengths 1 and 64. Run it: `lab test a camera_id` → **2 passed**. Green already? Yes, and that's right: there's no limit, so every length is accepted. The *refused* side is the one that's red.

**Your turn:** write `test_a_camera_id_outside_1_to_64_characters_is_refused` at the TODO. It takes **two** values per case, a length and the reason you expect, so `parametrize` gets a tuple of names and a list of pairs:
```python
# a different problem: a PIN must be 4 to 6 digits
@pytest.mark.parametrize(("pin", "reason"), [("123", "too_short"), ("1234567", "too_long")])
def test_a_pin_outside_4_to_6_digits_is_refused(pin: str, reason: str) -> None: ...
```
Inside, the same shape as `test_a_timestamp_without_a_time_zone_is_rejected`: `pytest.raises`, then assert `error.value.errors()[0]["type"] == reason`.

**Check:** `lab test a camera_id` → **2 failed, 2 passed**, and both failures say `Failed: DID NOT RAISE ValidationError`. That's the bug, caught by a test.
**Commit:** `lab save "failing regression test: a camera id outside 1 to 64 characters is refused"`

<details><summary>Hint: <code>TypeError: … missing 1 required positional argument</code></summary>The first argument of <code>parametrize</code> must name both parameters, as a tuple: <code>("length", "reason")</code>, and the function must take both.</details>

---

## Step 4: Green, and the contract (5 min) · new idea

**Idea: give a text field its limits.** `Field(...)` (already imported in `events.py`, you used it for `confidence`) also takes `min_length` and `max_length` for text. Pydantic then refuses shorter or longer strings with the reasons `string_too_short` and `string_too_long`, and writes `minLength` / `maxLength` into the JSON Schema.

Example on a different problem (a username):
```python
class Account(BaseModel):
    username: str = Field(min_length=3, max_length=20)
```

**Your turn:** give `camera_id` in `services/ingest-api/src/ingest_api/events.py` the limits from your spec.
**Check:** `lab test a camera_id` → **4 passed**, and `lab test a` → everything passed.
**Commit:** `lab save "a camera id is 1 to 64 characters"`

**The contract:** regenerate the JSON Schema (the same command as Day 004's drill A), and look at the diff:
```bash
uv run --package ingest-api python -c "import json; from ingest_api.events import CameraDetection; print(json.dumps(CameraDetection.model_json_schema(), indent=2))" > docs/contracts/schemas/camera-detection.v1.json
git diff docs/contracts/schemas/camera-detection.v1.json
```
**Expected:** two new lines under `camera_id`: `"maxLength": 64` and `"minLength": 1`. Nothing else changes.
**Commit:** `lab save "contract: camera id length"`

**Done when:**
```bash
lab test a camera_id                                  # 4 passed
openspec validate limit-camera-id-length --strict
```
and the issue number and test name are in the session sheet. Then compare with `lab answer c`.

---

## Words from today
- **regression test:** a test that pins a bug that was found, so it can't come back unnoticed
- **defect report:** title, steps, expected, actual, impact: enough for someone else to reproduce it
- **input length validation:** a minimum and maximum length for every text field (OWASP API4)
- **boundary value analysis:** test the last value inside each edge and the first one outside
