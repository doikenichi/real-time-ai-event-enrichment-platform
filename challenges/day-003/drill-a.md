# Practice drill A: make the green tests prove the rules (≈20 min at your pace)

The warm-up for Challenge A is a real fix to the product, from yesterday's review (`challenges/day-002/REVIEW.md`, A, issues 1 to 4). `CameraDetection` still accepts a time without a time zone and any word as a label, but every test is green. Today you make the tests **prove** the rules, then make the code follow them. Challenge A then sends this exact model over HTTP, so a hole here would be a hole in the API.

**Concepts (all review, no new ones):** red → green, Pydantic constraints, `Literal` (the Python twin of your TypeScript union type), and `pytest.mark.parametrize`, explained properly this time.
**Start the timer first:** `lab start 003`, then keep `lab watch a` open in a second terminal.
**Answer sheet:** `lab answer drill-a`, after you've tried.

## 1. Spec first (2 min)
Open `openspec/changes/add-camera-detection-event/specs/event-schema/spec.md`. Replace the TODO comment with the scenario **"a timestamp without a time zone is rejected"**, in the same GIVEN / WHEN / THEN shape as the others. Say what the input looks like (`2026-11-30T02:14:05`, no offset) and the reason the test will check (`timezone_aware`).

Then add one more scenario under the first requirement: **"an unknown label is rejected"** (for example `banana`), with the reason `literal_error`.

**Check:** `openspec validate add-camera-detection-event --strict` → `Change 'add-camera-detection-event' is valid`.

## 2. Find the bug by making it fail for the right reason (4 min)
Open `services/ingest-api/tests/test_events.py`, line 57. Look closely at the key: `"observed_at "`. There's a **space** before the closing quote. That key is an unknown field, so `extra="forbid"` rejects it, and the test is green for the wrong reason.

Fix it in two moves:
1. Remove the space, so the key is exactly `"observed_at"`.
2. **Pin the reason.** Keep the error (`with pytest.raises(ValidationError) as error:`, like the identity test above it), and after the block assert `error.value.errors()[0]["type"] == "timezone_aware"`. Now a typo would fail the test, because the reason would be `extra_forbidden`.

**Check:** `lab test a timestamp`. **Expected:** `1 failed`, with `Failed: DID NOT RAISE`. The model accepts the naive time. **That's the real red** you didn't see yesterday.
**Commit:** `lab save "failing test: a timestamp without a time zone is rejected"`

## 3. Green: a datetime that requires a zone (3 min)
In `ingest_api/events.py`, change the type of `observed_at` to Pydantic's datetime that **requires** a time zone. You looked for it yesterday: it's in the "Datetimes" section of the Pydantic docs, and its name starts with "Aware".

While you're in the file, switch `model_config` to the documented form: `ConfigDict(extra="forbid", frozen=True)` (import `ConfigDict` from `pydantic`).

**Check:** `lab test a events` → **7 passed**, then `lab test a` → **12 passed** (5 health + 7 events). **Commit:** `lab save "timestamps need a time zone"`

## 4. Parametrize, properly this time (2 min, reading)
You asked for this one. `@pytest.mark.parametrize` runs **one test function several times**, once per value, and reports each run as its own test.

An example on a different problem: a ticket machine that must refuse bad coins.
```python
@pytest.mark.parametrize("coin", [0, -1, 3])          # 1. the parameter's name, then its values
def test_a_bad_coin_is_refused(coin: int) -> None:     # 2. the same name, as an argument
    with pytest.raises(ValueError):
        insert_coin(coin)                               # 3. runs three times: 0, then -1, then 3
```
1. The first argument is the **name** (a string), the second is the **list of values**.
2. The test function takes an argument with **exactly that name**. pytest fills it in.
3. The run shows `test_a_bad_coin_is_refused[0]`, `[-1]` and `[3]`: three tests. If only `3` is accepted by mistake, you see exactly which one failed.

Why bother? You test **the edges** (here: zero, a negative, an odd value) without copying the test three times. In your file, the confidence test (`-0.1` and `1.5`) and the identity test are built this way.

## 5. Your turn: red for the label (5 min)
In `test_events.py`, write **`test_an_unknown_label_is_rejected`**, parametrized over three words a camera must never send: `"banana"`, `"Person"` (capital P) and `""` (empty). Copy the shape of the identity test, and assert the reason is `literal_error`.

**Check:** `lab test a label`. **Expected:** `3 failed`, each with `DID NOT RAISE`.
**Commit:** `lab save "failing test: an unknown label is rejected"`

## 6. Green: only four words (2 min)
Give `label` a `Literal` type with the four labels from the spec. It's the Python twin of your `ServiceState` union in TypeScript (`"ready" | "unavailable" | "unknown"`).

**Check:** `lab test a events` → **10 passed**, `lab test a` → **15 passed**, then `lab check a` → ruff and mypy clean.
**Commit:** `lab save "labels are person, vehicle, animal or package"`

## 7. Close the change (2 min)
Regenerate the contract (same command as Day 002, guide-a step 7), so `observed_at` and `label` show their new rules (`"enum"` for the label). Then archive the finished change:
```bash
uv run --package ingest-api python -c "import json; from ingest_api.events import CameraDetection; print(json.dumps(CameraDetection.model_json_schema(), indent=2))" > docs/contracts/schemas/camera-detection.v1.json
openspec validate add-camera-detection-event --strict && openspec archive add-camera-detection-event -y
```
**Commit:** `lab save "camera detection schema v1: labels and aware timestamps"`

<details><summary>Hint 1: the red in step 2 still says <code>extra_forbidden</code></summary>The space is still in the key. Delete the whole key and retype it: <code>"observed_at"</code>.</details>
<details><summary>Hint 2: the type name</summary>It's imported from <code>pydantic</code>, next to <code>BaseModel</code>. Its opposite, which forbids a zone, starts with "Naive".</details>
<details><summary>Hint 3: the reason for an empty label</summary><code>""</code> isn't one of the four words, so its reason is also <code>literal_error</code>. If you see <code>string_too_short</code>, you added a length rule to <code>label</code>; the <code>Literal</code> alone is enough.</details>

**Stretch (optional):** the review's issue 3. Give `camera_id` `min_length=1` and `max_length=64`, test-first, with a parametrized test over `""` and `"x" * 65`.
