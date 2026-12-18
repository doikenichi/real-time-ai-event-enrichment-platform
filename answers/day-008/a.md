# Answer sheet: Day 008, challenge A (the rejection log names only unknown fields)

> Verified? **Yes**, on 2026-12-17, with Python 3.15 (beta 4): the new test failed with `WARNING … detection_rejected` captured, then `lab test a` → 40 passed; `check-arc42.sh` → 2 FAIL before, only ok after; `openspec validate --strict` valid; ruff and `mypy --strict` on `src` clean.

## The answer
The spec refinement, last scenario:
```markdown
- **AND** the log doesn't name `confidence`
```
The test, at the end of `services/ingest-api/tests/test_events_api.py`:
```python
@pytest.mark.asyncio
async def test_an_invalid_value_writes_no_rejection_log(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level("WARNING")  # capture WARNING and above
    async with client() as http:
        response = await http.post(
            "/events", json={**VALID_DETECTION, "confidence": 1.5}
        )

    assert response.status_code == 422  # refused, so the handler did run
    assert rejection_logs(caplog) == []
```
The handler in `services/ingest-api/src/ingest_api/app.py` (plus `from ingest_api.rejections import refused_field_names` at the top):
```python
        refused = refused_field_names(exc.errors())
        if refused:  # an empty list is falsy: nothing unknown, nothing to log
            logger.warning("detection_rejected", extra={"refused_fields": refused})
```
arc42 §8.1 in `docs/architecture/README.md`:
```markdown
**Where it is enforced:** the validation handler in [services/ingest-api/src/ingest_api/app.py](../../services/ingest-api/src/ingest_api/app.py) asks `refused_field_names` (`rejections.py`) for the names of the fields the schema doesn't define (`extra_forbidden` errors), and logs only those names, only when there is at least one.
**Tests:** `test_an_identity_attribute_is_logged_without_its_value`, `test_two_unknown_fields_are_named_in_one_log_record` and `test_an_invalid_value_writes_no_rejection_log` in `services/ingest-api/tests/test_events_api.py`; `test_only_the_unknown_fields_are_named` in `test_rejections.py`.
```

## Line by line
- `assert response.status_code == 422`: proves the handler **ran**. Without it, a test where the request never reached the handler would also find "no log".
- `assert rejection_logs(caplog) == []`: the whole list, compared with an empty list. `len(...) == 0` works too; `== []` shows the unexpected records in the failure message.
- `caplog.set_level("WARNING")`: makes sure a warning would be captured if it were written. Without a level, a quiet test could be quiet only because the record was filtered out.
- `refused = refused_field_names(exc.errors())`: the handler asks the drill's function; the decision lives in one tested place.
- `if refused:` an empty list counts as false in Python, so no record is written when nothing unknown was sent.
- The `errors=[…]` list of the 422 answer is unchanged: the client still learns about every problem. Only the *security log* is narrower.

## Why this way
- **Negative test, red first:** today's handler does log `confidence`, so the test fails before the fix. That red run is your proof that the test can see a log at all.
- **Two layers, two jobs:** the drill's unit tests cover every combination of error types cheaply; one API test proves the handler is wired to the function. That's the test pyramid in miniature.
- **Docs checked by a script:** `check-arc42.sh` turns "the docs name real tests" into a check. Teams do the same with link checkers and with OpenSpec's `validate`.

## Common mistakes
- Keeping the old list next to the helper: `if field_errors and refused_field_names(exc.errors()) != []:` while still logging `field_errors`. Green for the "invalid value" test, but the log still names `confidence` when an unknown field comes with it; `test_only_the_unknown_fields_are_named` catches it. The helper *replaces* the old list. *(Added 2026-12-18, from the Day 008 review.)*
- Putting the `assert` inside `async with` after the request: fine here, but keep asserts after the block, as in Day 006.
- Using the filtered list for the 422 answer too: the client would no longer see `#/confidence`.
- Forgetting the import: `NameError: name 'refused_field_names' is not defined` at the first invalid request, not at start-up.
- Leaving arc42 with old names, or names without backticks: the check only reads names in backticks.

## Check yourself
1. Which assertion stops this negative test from passing when the handler never runs?
2. Why does the 422 answer still list `#/confidence` while the log doesn't?
3. Name a field error that, before today, was logged as "refused" although the camera did nothing wrong with identity data.
