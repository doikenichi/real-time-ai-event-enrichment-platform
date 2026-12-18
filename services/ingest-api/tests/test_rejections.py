"""Day 008 · drill A: which fields does the rejection log name?

RED until you create `src/ingest_api/rejections.py` with `refused_field_names`.
Challenge A's handler then calls it with `exc.errors()`.

A pure function: a list in, a list out. No FastAPI, no logging, no network, so these
tests need no client and run in milliseconds.

Scenarios: openspec/changes/log-only-unknown-fields/specs/event-ingest/spec.md
"""

from typing import Any

from ingest_api.rejections import refused_field_names


def error(error_type: str, field: str) -> dict[str, Any]:
    """One validation error, shaped like the ones Pydantic gives the handler.

    `type` says WHY it failed; `loc` says WHERE: ("body", "<field>") for a JSON body.
    `input` holds the value that was sent. Your function must never read it (ADR-0007).
    """
    return {"type": error_type, "loc": ("body", field), "msg": "...", "input": "SECRET"}


def test_an_unknown_field_is_named() -> None:
    errors = [error("extra_forbidden", "face_embedding")]

    assert refused_field_names(errors) == ["face_embedding"]


def test_a_value_out_of_range_is_not_named() -> None:
    errors = [error("less_than_equal", "confidence")]

    assert refused_field_names(errors) == []


def test_only_the_unknown_fields_are_named() -> None:
    errors = [
        error(error_type="extra_forbidden", field="face_embedding"),
        error(error_type="less_than_equal", field="confidence"),
        error(error_type="extra_forbidden", field="vehicle_speed"),
    ]

    assert refused_field_names(errors) == ["face_embedding", "vehicle_speed"]
