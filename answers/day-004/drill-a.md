# Answer sheet: Day 004, drill A (test both sides of the line)

> Verified? **Not run.** Pydantic and pytest can't be installed in the mentor's sandbox this run (no package network). The test and the fix follow the same pattern that was run on Day 003 (Pydantic 2.13). Run `lab test a every_label` → before the fix `3 failed, 1 passed`; after it `4 passed`; then `lab test a` → 24 passed.

## The answer
The test, in `services/ingest-api/tests/test_events.py`, under `test_a_valid_detection_is_accepted`:
```python
@pytest.mark.parametrize("label", ["person", "vehicle", "animal", "package"])
def test_every_label_in_the_spec_is_accepted(label: str) -> None:
    detection = CameraDetection.model_validate({**VALID_DETECTION, "label": label})

    assert detection.label == label
```
The fix, in `services/ingest-api/src/ingest_api/events.py`:
```python
    label: Literal["person", "vehicle", "animal", "package"]
```
The contract, regenerated:
```json
    "label": {
      "enum": ["person", "vehicle", "animal", "package"],
      "title": "Label",
      "type": "string"
    },
```
(The generator prints each value on its own line; that's the same JSON.)

## Line by line
- `@pytest.mark.parametrize("label", [...])`: the four words come from the **spec's requirement**, not from the code. A test that copies its expected values from the code under test can only confirm the code agrees with itself.
- `model_validate({**VALID_DETECTION, "label": label})`: start from the J2 detection (valid in every other way), and change **one** thing. If it fails, only the label can be the reason.
- No `pytest.raises` here: this is the *accepted* side. If validation raises, pytest reports the `ValidationError` with `literal_error`, which is exactly the red you should see for `vehicle`, `animal` and `package`.
- `assert detection.label == label`: proves the value is kept as sent, not just that nothing crashed.
- The `Literal` in the spec's order: order doesn't change validation, but it makes the code, the spec and the JSON Schema easy to compare side by side.

## Why this way
| Choice | Alternative | Trade-off |
|---|---|---|
| Test **every** allowed label | one or two "typical" labels | with 4 values, all four cost one line. With 200 values (country codes), you'd pick a few per class plus the edges, and add a test that the list equals a source of truth. |
| A parametrized test per side (accepted, refused) | one test with a list of `(label, should_pass)` pairs | two tests read as two scenarios, matching the spec. One mixed table hides which side broke. |
| Regenerate the JSON Schema from the model | edit the JSON by hand | generated means the contract can't drift from the code. Later, a CI check will fail when they differ. |

**Industry terms:** *equivalence partitioning*, *boundary value analysis* (its partner for ranges, like `confidence`), *single source of truth*, *schema drift*.

## Common mistakes, and what catches them
- **Copying the list from `events.py`** → `4 passed` straight away with the wrong list. The drill's step 3 says the red must be `3 failed, 1 passed`.
- **Fixing the code before running the new test** → you never see the red, so you can't tell it would have caught the bug.
- **A typo in the `Literal`** (`"Vehicle"`) → the accepted test fails for `vehicle`, and the "unknown label" test may pass `Person`-style values. Both sides together pin it.
- **Forgetting to regenerate the schema** → the code is right, but every consumer still reads the old `enum`. `git diff docs/contracts/schemas/camera-detection.v1.json` shows nothing.

## Check yourself
1. Your refused-label test has `"Person"`. Which equivalence class does it represent, and why is it worth its own case?
2. If product adds `bicycle` next month, which tests change, and which file changes first?
3. Why is "the test's expected values come from the code" a weak test, even when it's green?
