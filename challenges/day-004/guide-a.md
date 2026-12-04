# Guide for Challenge A: refused fields are logged without their values

Level 1 (guided). One idea per step, a tiny example on a *different* problem first, then your turn and a check. Commit at every red and green step with `lab save "…"` (in the terminal). Open hints one at a time. Stuck for 10 minutes? Ask Claude or Codex: *"explain step N of day-004 guide-a, don't give me the code"*.

Time: about 28 minutes at your pace, after drill A (11 min). All paths are written from the repo root.

**Fast path** (read the full steps only when you need them):
1. Drill A is done and saved (`lab test a` → 24 passed). Add the "two unknown fields are named in one log record" scenario to `openspec/changes/log-rejected-fields-safely/specs/event-ingest/spec.md`.
2. `bash challenges/day-004/setup.sh`, then write `test_two_unknown_fields_are_named_in_one_log_record` under the TODO it added → `lab test a log` → **2 failed**, with `assert 0 == 1`. `lab save`.
3. In `services/ingest-api/src/ingest_api/app.py`: a module logger, and in the validation handler one `logger.warning("detection_rejected", extra={"refused_fields": [...]})` with the **names** of `extra_forbidden` errors → **2 passed**. `lab save`.
4. `lab check a`, then arc42 §8 in `docs/architecture/README.md`: "Logging without personal data". `lab save`.
5. `openspec validate log-rejected-fields-safely --strict`, then the exploratory session.

---

## Step 1: Your spec refinement (2 min)
Open `openspec/changes/log-rejected-fields-safely/specs/event-ingest/spec.md`. Read the one scenario: a `face_embedding` is refused, **one** warning names it, and its value is in **no** log record.

**Your turn:** replace the TODO comment with the scenario **"two unknown fields are named in one log record"**: a detection with `face_embedding` **and** `plate_number`. How many records? Which names? Which values must be missing? GIVEN / WHEN / THEN, like the one above it. Then delete the TODO comment (yesterday's stayed behind).

**Check:** `openspec validate log-rejected-fields-safely --strict` → `Change 'log-rejected-fields-safely' is valid`.

---

## Step 2: New idea 1, a test that reads the logs (8 min)

**Idea: `caplog`, a notebook of log records.** When code calls `logger.warning(...)`, Python's `logging` builds a **log record**: an object with the message, the level (`WARNING`), the logger's name, and any extra fields you attached. pytest's **`caplog`** fixture collects every record written during one test, so the test can read them. You met a notebook like this on Day 002: the spy's `checks_called` list. `caplog` is the same idea, built in.

A **fixture** is something pytest hands to a test when the test asks for it by name, as a parameter. You don't call it; you just name it.

**Example (a different problem: a thermostat that warns when it's too hot):**
```python
def test_overheating_is_logged(caplog: pytest.LogCaptureFixture) -> None:  # 1. ask for caplog
    caplog.set_level("WARNING")                                             # 2. what to collect
    thermostat.read(celsius=41)                                             # 3. run the code
    assert caplog.records[0].getMessage() == "overheating"                  # 4. read the notebook
```
1. Naming the parameter `caplog` is enough: pytest fills it in.
2. Collect records at `WARNING` and above (`ERROR`, `CRITICAL`).
3. Run the code under test, as usual.
4. `caplog.records` is a list of records; `getMessage()` gives the message text.

**Your turn, part 1:** run the setup. It appends one test to `services/ingest-api/tests/test_events_api.py`:
```bash
bash challenges/day-004/setup.sh
```
Read the new test at the end of the file. Three things to notice:
- `rejection_logs(caplog)` keeps only the records whose message is `detection_rejected`, so other logs can't confuse the test.
- `vars(record)` turns a record into a dict of **all** its attributes, including extra fields such as `refused_fields`.
- The privacy check runs on `repr(vars(record))` for **every** record, not on `caplog.text`. Why? `caplog.text` holds only the formatted *message* lines. A value hidden in an extra field wouldn't be in it, and the test would be green for the wrong reason (you know that one by now).

**Your turn, part 2:** under the TODO the setup added, write **`test_two_unknown_fields_are_named_in_one_log_record`**. Copy the shape of the test above it. Send `face_embedding` and `plate_number` (reuse your Day 003 plate value), and assert: one record, both names in order, and neither value in any record.

**Check:** `lab test a log`. **Expected:** `2 failed`, each with `assert 0 == 1`: no `detection_rejected` record yet. That's the right reason.
**Commit:** `lab save "failing tests: refused fields are logged without their values"`

<details><summary>Hint: my test passes already</summary>It can't yet: nothing logs. Check that it asserts <code>len(logs) == 1</code> on <code>rejection_logs(caplog)</code>, and that it has <code>caplog</code> as a parameter.</details>

---

## Step 3: New idea 2, a logger with structured fields (10 min)

**Idea: a module logger, and `extra`.** Each Python module gets its own **logger**, named after the module, with one line at the top of the file. Then `logger.warning("message", extra={...})` writes one record at the `WARNING` level, and every key in `extra` becomes a field on the record. A log tool (Loki, Datadog, CloudWatch) can then search by field: "every `detection_rejected` where `refused_fields` contains `face_embedding`". That's **structured logging**: a short, fixed message, plus fields, instead of one long sentence with values glued in.

**Example (the thermostat again):**
```python
import logging

logger = logging.getLogger(__name__)                 # 1. one logger per module, at the top

def read(celsius: float) -> None:
    if celsius > 40:
        logger.warning("overheating", extra={"sensor": "kitchen"})   # 2. fixed message, fields
```
1. `__name__` is the module's own name (`thermostat`, or for you `ingest_api.app`), so every record says where it came from.
2. The message never changes, so it's easy to search and count. The details go in `extra`.

**Two traps:**
- `extra` keys can't reuse a name a record already has (`name`, `message`, `args`…): Python raises `KeyError: "Attempt to overwrite 'name' in LogRecord"`. `refused_fields` is safe.
- **Never log `exc.errors()`, `str(exc)` or the request body.** Each error in `exc.errors()` has an `input` with the refused value: that's the face embedding, now in your logs. Log only what you choose, field by field.

**Your turn:** in `services/ingest-api/src/ingest_api/app.py`:
1. At the top: `import logging`, and below the imports, a module logger.
2. In your validation handler, before the `return`: build a list of the **names** of refused fields. A refused field is an error whose `type` is `"extra_forbidden"`; its name is the **last** part of its `loc` (for `("body", "face_embedding")` that's `"face_embedding"`).
3. **Only if** that list isn't empty: one `logger.warning("detection_rejected", extra={"refused_fields": ...})`.

**Check:** `lab test a log` → **2 passed**. Then `lab test a` → **26 passed**: the old tests still pass, because the answer didn't change.
**Commit:** `lab save "refused fields are logged by name, never by value"`

<details><summary>Hint 1: the shape of the list</summary>A list comprehension with an <code>if</code> at the end, like the one that builds your <code>errors</code> list: <code>[... for error in exc.errors() if ...]</code>.</details>
<details><summary>Hint 2: the last part of the loc</summary><code>error["loc"][-1]</code>. Wrap it in <code>str(...)</code>, so the list is always strings.</details>
<details><summary>Hint 3: <code>assert 2 == 1</code></summary>You log once per error, inside a loop. Build the whole list first, then log once.</details>
<details><summary>Hint 4: the privacy assertion fails</summary>Something you logged contains the value. Print <code>vars(record)</code> for the failing record (add a <code>print</code> in the test for a moment) and find which field has it.</details>

---

## Step 4: Refactor, while green (2 min)
Run `lab check a` → ruff and mypy `--strict` clean. If the handler is getting long, you may move the list of names into a small function (`def refused_fields(errors) -> list[str]`) above `create_app`. Optional: green is enough.

**Commit (if you changed something):** `lab save "refactor: refused field names in one helper"`

---

## Step 5: Docs, a cross-cutting concept (4 min)
**Idea:** arc42 §8, "Cross-cutting concepts", records the rules that apply **everywhere** in the system, not in one component: how errors look, how time is handled, what logs may contain. Each concept is short: the rule, why, and where it's enforced and tested.

**Worked example (a different system: an online shop):**
```markdown
### 8.1 Money amounts
- **Rule:** amounts are integers in cents, with a currency code (`{"amount": 1999, "currency": "CAD"}`); never floats.
- **Why:** floats round (0.1 + 0.2 ≠ 0.3), so totals drift.
- **Enforced in:** the `Money` value object (`shop/money.py`).
- **Tested by:** `test_amounts_are_whole_cents`, `test_a_float_amount_is_refused`.
```

**Your turn:** in `docs/architecture/README.md`, under `## 8. Cross-cutting concepts`, replace the `*TBD:*` line with `### 8.1 Logging without personal data`, in the same four-line shape: the rule (names, never values), why (ADR-0007; logs are copied to places nobody reviews), where it's enforced (the handler in `services/ingest-api/src/ingest_api/app.py`), and the two tests. Keep the list of TBD topics as one line below it.

**Check:** `grep -c "### 8.1 Logging without personal data" docs/architecture/README.md` → `1`, and `openspec validate log-rejected-fields-safely --strict` passes.
**Commit:** `lab save "arc42: logging without personal data"`

Next: the exploratory session in the README (15 min).

---

## Glossary
- **Log record:** one entry written by a logger: the message, level, logger name, time, and extra fields.
- **Log level:** how serious a record is: `DEBUG` < `INFO` < `WARNING` < `ERROR` < `CRITICAL`. A refused detection is a `WARNING`: nothing broke, but someone should know.
- **Fixture (pytest):** a helper pytest passes to a test that names it as a parameter, such as `caplog` or `tmp_path`.
- **Structured logging:** a fixed message plus named fields, so logs can be searched and counted like data.
- **Module logger:** `logging.getLogger(__name__)`, one per file, named after the module.
- **PII (personally identifiable information):** data that identifies a person, such as a face embedding or a plate number.

## Learn more
- [Python: Logging HOWTO](https://docs.python.org/3/howto/logging.html) · [pytest: how to manage logging (`caplog`)](https://docs.pytest.org/en/stable/how-to/logging.html)
- [OWASP Logging Cheat Sheet: data to exclude](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [arc42 §8: cross-cutting concepts](https://docs.arc42.org/section-8/)
