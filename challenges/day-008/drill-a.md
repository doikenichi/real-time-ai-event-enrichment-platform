# Practice drill A: which fields does the rejection log name? (≈8 min at your pace)

A small, real piece of `ingest-api`: one **pure function** (a list in, a list out; no FastAPI, no logging) that picks the unknown fields out of the validation errors. Challenge A's handler calls it, so the handler stays one line.

**Concepts:** a list comprehension with a filter (**new**), and expected values written out, never computed by the code under test (**new**, the B-fix's idea in Python).
**First:** `lab start 008`, and keep `lab watch a` open in a second terminal.
**Answer sheet:** `lab answer drill-a`, after you've tried.

**Fast path:**
1. `bash challenges/day-008/setup.sh drill-a` → `lab test a rejections` → `No module named 'ingest_api.rejections'`. `lab save`.
2. Create `services/ingest-api/src/ingest_api/rejections.py` with `refused_field_names(errors)` → **2 passed**. `lab save`.
3. Write the mixed test at the TODO → green at once? Break your function on purpose, see it red, undo → **3 passed**. `lab save`.

## 1. Red (2 min)
```bash
bash challenges/day-008/setup.sh drill-a
lab test a rejections
```
Read `services/ingest-api/tests/test_rejections.py`. The helper `error(...)` builds one error the way Pydantic shapes it: `type` says **why** it failed, `loc` says **where**. You already used both in Day 003's handler.

**Check:** `ModuleNotFoundError: No module named 'ingest_api.rejections'`. Red for the right reason.
**Commit:** `lab save "failing tests: which fields the rejection log names"`

## 2. Green: keep only some items (4 min)
**Idea:** you know `[f(x) for x in items]` from `app.py`: it makes a new list, one item per item. Add `if <condition>` at the end, and only the items that pass the condition get in. That's a **filter**.

**Example (a different problem: a library's overdue books):**
```python
loans = [
    {"title": "Dune", "days_late": 3},
    {"title": "Emma", "days_late": 0},
]
overdue_titles = [loan["title"] for loan in loans if loan["days_late"] > 0]
# ["Dune"]
```
Read it left to right: *the title, for each loan, if it's late*.

**Your turn:** create `services/ingest-api/src/ingest_api/rejections.py` with:
```python
from collections.abc import Mapping, Sequence
from typing import Any


def refused_field_names(errors: Sequence[Mapping[str, Any]]) -> list[str]:
    """The names of the fields the schema doesn't define, in the order they were sent."""
    ...  # your one line here
```
The type says: *a sequence (list or tuple) of dictionaries*, which is what `exc.errors()` gives. Which error **type** means "a field the schema doesn't define"? Look at the first test.

**Check:** `lab test a rejections` → **2 passed**.
**Commit:** `lab save "drill: the rejection log names unknown fields only"`

<details><summary>Hint 1: which part of <code>loc</code> is the field?</summary>Day 003's handler already takes it: the <em>last</em> item of <code>loc</code>, as a <code>str</code>.</details>
<details><summary>Hint 2: <code>KeyError: 'type'</code>, or a test gets the wrong list</summary>Compare <code>error["type"]</code> (a key of the dictionary) with the text <code>"extra_forbidden"</code>, using <code>==</code>.</details>

## 3. Can this test fail? (2 min)
At the TODO, write **`test_only_the_unknown_fields_are_named`**: three errors (unknown, out of range, unknown), and the expected list **written out**, as a literal.

**Before you run it, predict:** red or green? Your step 2 code already filters, so it's probably **green at once**. A test that has never been red hasn't proved it can fail. So prove it:
1. In `rejections.py`, delete your `if …` part for a moment → `lab test a rejections` → the new test (and one other) **fail**. Good: they can fail.
2. Undo (Ctrl+Z) → **3 passed**.

This is the B-fix's idea, done by hand. Tools that do it automatically are called **mutation testing**.

**Commit:** `lab save "drill: only the unknown fields are named, in order"`

**Done when:** `lab test a rejections` → 3 passed, and `lab check a` is clean.
