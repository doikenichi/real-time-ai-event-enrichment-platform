# Answer sheet: Day 004, challenge A (refused fields are logged without their values)

> Verified? **Partly.** FastAPI can't be installed in the mentor's sandbox this run, so the tests weren't run end to end. The logging part was run with the standard library on Python 3.13: a record written with `extra={"refused_fields": ["face_embedding"]}` has `vars(record)["refused_fields"] == ["face_embedding"]`, its `repr(vars(record))` doesn't contain the value, and `extra={"name": ...}` raises `KeyError: "Attempt to overwrite 'name' in LogRecord"`. Run `lab test a log` → 2 passed, and `lab test a` → 26 passed.

This builds on drill A (the labels) and on your Day 003 handler: the answer to the client doesn't change at all; the handler only gains one log line.

## The answer
The spec scenario, in `openspec/changes/log-rejected-fields-safely/specs/event-ingest/spec.md`:
```markdown
#### Scenario: two unknown fields are named in one log record
- **GIVEN** a detection that also has `face_embedding` and `plate_number`
- **WHEN** it is sent to `POST /events`
- **THEN** one warning log names `face_embedding` and `plate_number` as refused
- **AND** neither value appears in any log record
```
Your test, at the end of `services/ingest-api/tests/test_events_api.py`:
```python
@pytest.mark.asyncio
async def test_two_unknown_fields_are_named_in_one_log_record(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level("WARNING")
    plate_number = "wild rose county"
    async with client() as http:
        await http.post(
            "/events",
            json={**VALID_DETECTION, "face_embedding": FACE_EMBEDDING, "plate_number": plate_number},
        )

    logs = rejection_logs(caplog)
    assert len(logs) == 1
    assert vars(logs[0])["refused_fields"] == ["face_embedding", "plate_number"]
    for record in caplog.records:
        assert FACE_EMBEDDING not in repr(vars(record))
        assert plate_number not in repr(vars(record))
```
The code, in `services/ingest-api/src/ingest_api/app.py` (only the new parts):
```python
import logging
...
logger = logging.getLogger(__name__)
...
    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        refused = [
            str(error["loc"][-1])
            for error in exc.errors()
            if error["type"] == "extra_forbidden"
        ]
        if refused:
            logger.warning("detection_rejected", extra={"refused_fields": refused})
        return problem(422, "Unprocessable Content", errors=[...])  # as on Day 003
```
The docs, in `docs/architecture/README.md`:
```markdown
## 8. Cross-cutting concepts
### 8.1 Logging without personal data
- **Rule:** logs name refused or sensitive fields, never their values; messages are fixed (`detection_rejected`), details go in named fields.
- **Why:** ADR-0007 (no identity data), OWASP Logging Cheat Sheet (data to exclude); logs are copied to tools and people nobody reviews.
- **Enforced in:** the validation handler in `services/ingest-api/src/ingest_api/app.py`.
- **Tested by:** `test_an_identity_attribute_is_logged_without_its_value`, `test_two_unknown_fields_are_named_in_one_log_record`.

*TBD:* observability, retries, security, testing strategy.
```

## Line by line
- `logger = logging.getLogger(__name__)`: one logger per module, named `ingest_api.app`. Records carry that name, so you can filter or silence one module later.
- `str(error["loc"][-1])`: the **last** part of the location is the field's name (`("body", "face_embedding")` → `"face_embedding"`). `str` keeps the list typed as strings even if a part is a number.
- `if error["type"] == "extra_forbidden"`: only unknown fields are "refused fields"; a bad confidence is a different story (the stretch asks whether it should log).
- `if refused:`: an empty list is false in Python, so no log for detections that are only out of range.
- `logger.warning("detection_rejected", extra={...})`: one record, a fixed message, the names in a field. Never `exc.errors()`, `str(exc)` or the body: all three contain `input`.
- In the test, `for record in caplog.records: ... repr(vars(record))`: checks **every attribute of every record**. `caplog.text` would only see the message line, so a value hidden in an extra field would slip through.

## Why this way
| Choice | Alternative | Trade-off |
|---|---|---|
| Fixed message + `extra` fields | an f-string message: `f"refused {fields}"` | the f-string reads nicely, but every message is different, so a log tool can't count or group them. Fields are searchable. |
| Log the **names** (allow-list what goes in) | log everything, then redact known keys (deny-list) | a deny-list misses the field nobody thought of. An allow-list fails safe. Redaction (pino `redact`, structlog processors) is a second layer, not the first. |
| `WARNING` | `INFO` or `ERROR` | nothing in Watchful broke (so not `ERROR`), but a camera is misconfigured and someone should look (more than `INFO`). |
| Standard `logging` now | structlog, or OpenTelemetry logs | Phase 4 adds both; they build on the same records, so this code and these tests stay. |
| `caplog` | mocking the logger | `caplog` checks what was really written, through the real logging machinery; a mock only checks that a method was called. |

**Industry terms:** *structured logging*, *data minimisation*, *PII*, *allow-list vs deny-list*, *log as an output* (observability testing), CWE-532 (*insertion of sensitive information into a log file*).

## Common mistakes, and what catches them
- **Logging inside the loop** (one record per error) → `assert 2 == 1` in the two-field test.
- **`extra={"name": ...}` or `{"message": ...}`** → `KeyError: Attempt to overwrite …` at the first refused request; every logging test errors.
- **`logger.warning("detection_rejected", extra={"errors": exc.errors()})`** → the privacy loop finds `0.12,0.98,0.33` in `vars(record)`.
- **Checking `caplog.text` only** → that leak above would pass. The starter test checks every attribute for this reason.
- **Writing the code before your own test** → the two-field test is green on its first run, and you can't tell whether it tests anything.

## Check yourself
1. Why is the privacy assertion on `repr(vars(record))` and not on `caplog.text`?
2. A detection has `face_embedding` **and** `confidence: 1.5`. How many log records, and what's in `refused_fields`?
3. In Phase 4 these records become JSON lines shipped to Loki. Which part of today's code changes, and which test still protects the rule?

## Compared with your solution (added with the Day 004 review, 2026-12-08)
Your handler (`app.py`, lines 84–86) and the reference differ in one line:
```python
# yours: every error's field
field_errors: list[str] = [str(error["loc"][-1]) for error in exc.errors()]
# reference: only the fields the schema doesn't define
refused = [str(error["loc"][-1]) for error in exc.errors() if error["type"] == "extra_forbidden"]
```
- Both pass the two tests, because both tests send **only** unknown fields. So the tests cover one side of the rule: "unknown fields are named". The other side, "a field that is *in* the schema but invalid is **not** named as refused", has no test. That's why yours is green.
- What yours does differently: `confidence: 1.5` → `refused_fields: ["confidence"]`; a missing `camera_id` → `["camera_id"]`; a body that isn't JSON → a character position such as `["12"]`. No value leaks (privacy holds), but the field's meaning ("refused because the schema doesn't define it") is wrong, and a dashboard counting refused fields would count range errors too.
- The test that pins the other side (Day 006 does it test-first):
```python
@pytest.mark.asyncio
async def test_an_invalid_known_field_is_not_logged_as_refused(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level("WARNING")
    async with client() as http:
        await http.post("/events", json={**VALID_DETECTION, "confidence": 1.5})

    assert rejection_logs(caplog) == []
```
- Your names (`field_errors`) vs `refused`: the variable holds the fields you will call "refused" in the log, so naming it after that word keeps code and log in step.
- `if field_errors:` is right: no record when there's nothing to say. Same in the reference.
