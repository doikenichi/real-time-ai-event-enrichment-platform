# Guide for Challenge A: the rejection log names only unknown fields

Level 2 (guided steps, shorter examples). Commit at every red and green step with `lab save "…"`. Stuck for 10 minutes? Open the next hint. Stuck for 15? Write `feedback: step N` on the PR and stop: I'll split the step.

Time: about 12 minutes at your pace, after drill A (8 min). All paths are from the repo root.

**Fast path:**
1. Spec (1 min): finish the last scenario's AND line in `openspec/changes/log-only-unknown-fields/specs/event-ingest/spec.md`.
2. Red (4 min): `bash challenges/day-008/setup.sh a`, write the test at the TODO → `lab test a invalid_value` → **1 failed**. `lab save`.
3. Green (3 min): in `app.py`'s handler, use the drill's `refused_field_names` → `lab test a` → **all passed**. `lab check a`, `lab save`.
4. Docs (4 min): arc42 §8.1 names the real tests → `bash challenges/day-008/check-arc42.sh` → all `ok`. `lab save`.

---

## Step 1: The spec (1 min)
Open `openspec/changes/log-only-unknown-fields/specs/event-ingest/spec.md`. The requirement now says "**and only those**". Two new scenarios: an invalid value writes **no** rejection log; and a mix names only the unknown field. Replace the TODO in the last scenario's AND line: what must that log **not** name?

**Check:** `openspec validate log-only-unknown-fields --strict` → `is valid`.

---

## Step 2: Red, a test that something did NOT happen (4 min)
```bash
bash challenges/day-008/setup.sh a
```
It adds a TODO at the end of `services/ingest-api/tests/test_events_api.py`.

**Idea:** testing that something *didn't* happen is easy to get green for the wrong reason. If the code never ran, or the log was filtered out, "no log" is also true. Two guards:
- assert the code **did** run: the answer is `422`
- see it **red** first, today, while the handler still logs every field

**Example (a different problem):** "a payment under the limit sends no fraud alert": first assert the payment went through, *then* assert the alert list is empty.

**Your turn:** write `test_an_invalid_value_writes_no_rejection_log`, by copying the shape of `test_an_identity_attribute_is_logged_without_its_value`:
- send `VALID_DETECTION` with `"confidence": 1.5`
- keep `caplog.set_level("WARNING")`: without it, the warning could be filtered before `caplog` sees it (yesterday's warm-up q1)
- assert the status code, then that `rejection_logs(caplog)` is an empty list

**Check:** `lab test a invalid_value` → **1 failed**, and the captured log shows `WARNING … detection_rejected`. Red for the right reason: today the handler logs `confidence`.
**Commit:** `lab save "failing test: an invalid value writes no rejection log"`

<details><summary>Hint: it's green already</summary>Is <code>caplog</code> a parameter of your test, and is the confidence really outside 0 to 1? Run it with <code>-k invalid_value -rA</code> to see the captured log.</details>

---

## Step 3: Green (3 min)
In `services/ingest-api/src/ingest_api/app.py`, `validation_error_handler`, the first line builds the names from **every** error. Replace it with a call to your drill's function. Import it at the top: `from ingest_api.rejections import refused_field_names`. Keep the `if` that logs only when the list isn't empty: that's what makes "no log" true.

**Check:** `lab test a` → **all passed** (40), then `lab check a` → clean.
**Commit:** `lab save "the rejection log names only unknown fields"`

<details><summary>Hint: the 422 answer changed too</summary>Only the <em>log</em> uses the new function. The <code>errors=[…]</code> list in the answer still goes over <em>every</em> error.</details>

---

## Step 4: Docs that name real tests (4 min)
```bash
bash challenges/day-008/check-arc42.sh
```
**Expected now:** two `FAIL` lines: arc42 §8.1 (`docs/architecture/README.md`) names two tests nobody wrote (my mistake from Day 004).

**Your turn:** in §8.1, update two lines:
- **Where it is enforced:** say that the handler asks `refused_field_names` for the unknown fields, and logs only their names
- **Tests:** list the real test names, in backticks, with their files: the two Day 004 log tests, today's test, and the drill's mixed test

**Check:** `bash challenges/day-008/check-arc42.sh` → only `ok` lines.
**Commit:** `lab save "arc42 8.1: the real tests, and the extra_forbidden filter"`

Then tick the boxes in `openspec/changes/log-only-unknown-fields/tasks.md`, and compare with `lab answer a`.

**Done when:**
```bash
lab test a                                            # 40 passed
lab check a                                           # clean
bash challenges/day-008/check-arc42.sh                # only ok
openspec validate log-only-unknown-fields --strict    # valid
```

## Words from today
- **list comprehension with a filter:** `[x for x in items if condition]`
- **negative test:** a test that something did *not* happen; prove the code ran, and see it red once
- **tautological test:** a test whose expected value comes from the code it tests, so it can't fail
- **mutation testing:** break the code on purpose and check that some test notices
