# Answer sheet: Day 008, drill A (which fields does the rejection log name?)

> Verified? **Yes**, on 2026-12-17, with Python 3.15 (beta 4): red (`No module named 'ingest_api.rejections'`), then 2 passed, then 3 passed; removing the `if` makes 2 tests fail; ruff and `mypy --strict` clean on `src`.

## The answer
`services/ingest-api/src/ingest_api/rejections.py`:
```python
"""Which fields a rejected detection is logged with (ADR-0007: names, never values)."""

from collections.abc import Mapping, Sequence
from typing import Any


def refused_field_names(errors: Sequence[Mapping[str, Any]]) -> list[str]:
    """The names of the fields the schema doesn't define, in the order they were sent."""
    return [
        str(error["loc"][-1]) for error in errors if error["type"] == "extra_forbidden"
    ]
```
(`ruff format` splits the line in three because it's longer than 88 characters.)

Your test, at the TODO:
```python
def test_only_the_unknown_fields_are_named() -> None:
    errors = [
        error("extra_forbidden", "face_embedding"),
        error("less_than_equal", "confidence"),
        error("extra_forbidden", "vehicle_speed"),
    ]

    assert refused_field_names(errors) == ["face_embedding", "vehicle_speed"]
```

## Line by line
- `Sequence[Mapping[str, Any]]`: "a list or tuple of read-only dictionaries". It's what `exc.errors()` gives, and it promises the function won't change them. Accept the widest type you need, return a precise one (`list[str]`).
- `str(error["loc"][-1])`: **where**: the last part of the location is the field. `str` because a location part can be a number (a list index, or a position in broken JSON).
- `for error in errors`: one pass over every error.
- `if error["type"] == "extra_forbidden"`: **why**: keep only "a field the schema doesn't define". This is the filter.
- The function never reads `error["input"]` (the value that was sent). That's the privacy rule, kept by design: a value you never touch can't leak.

## Why this way
- **A pure function**: same input, same output, no logging, no FastAPI. So the tests are one line each and run in milliseconds, and the handler that calls it stays tiny. That's the "functional core, imperative shell" idea: decisions in pure functions, I/O at the edges.
- **Filter on `type`, not on `msg`**: `msg` is English text that Pydantic may reword ("Extra inputs are not permitted"). `type` is documented and stable.
- **A list comprehension, not a loop with `append`**: when you build a new list from an old one, the listcomp says it in one line (FP ch. 2). If it needed two conditions and a transformation, a loop would read better.
- **Alternative:** `list(filter(...))` with `map` and `lambda` works too, but most Python code and style guides prefer the listcomp.

## Common mistakes
- Comparing `error["msg"]` with a text: works today, breaks on a Pydantic upgrade.
- Taking `loc[1]` instead of `loc[-1]`: right for a flat body, wrong for a nested one.
- Writing the expected value as `refused_field_names(errors)` or by copying the function's logic into the test: a **tautological test** (today's B-fix).
- Not checking that the step-3 test can fail. It's green at once; only breaking the code shows it's alive.

## Check yourself
1. Your step-3 test was green on its first run. What did you do to trust it anyway, and what do tools that automate this do?
2. Why is `str(...)` needed around the location part?
3. If a camera sends 500 unknown fields, how many log records does the handler write?
