"""Day 003 · Challenge A: tests for the event-ingest spec.

Each test is named after a scenario in
openspec/changes/accept-camera-detections/specs/event-ingest/spec.md.
These tests are RED until `create_app` has a `POST /events` route and a handler
that turns validation errors into problem details without values.
"""

from typing import Any

import httpx
import pytest
from ingest_api.app import create_app

# The back-door camera's detection from journey J2 (02:14:05 Alberta time, UTC-6).
VALID_DETECTION: dict[str, Any] = {
    "event_id": "6f1c2a4e-8b0d-4a51-9d3e-2c7f0e9b1a42",
    "camera_id": "back-door",
    "label": "person",
    "confidence": 0.91,
    "observed_at": "2026-11-30T02:14:05-06:00",
}

# A made-up face embedding. If this text ever shows up in a response, identity data leaked.
FACE_EMBEDDING = "0.12,0.98,0.33"
VEHICLE_SPEED = "60 km/h"
CONFIDENCE_OUT_OF_RANGE = 1.5


def client() -> httpx.AsyncClient:
    app = create_app(readiness_checks=[])
    return httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://test"
    )


def pointers(body: dict[str, Any]) -> list[str]:
    """The JSON Pointers of every error in a problem-details body, e.g. ['#/confidence']."""
    return [error["pointer"] for error in body["errors"]]


@pytest.mark.asyncio
async def test_a_valid_detection_is_accepted() -> None:
    async with client() as http:
        response = await http.post("/events", json=VALID_DETECTION)

    assert response.status_code == 202


@pytest.mark.asyncio
async def test_an_identity_attribute_is_refused_without_its_value() -> None:
    async with client() as http:
        response = await http.post(
            "/events", json={**VALID_DETECTION, "face_embedding": FACE_EMBEDDING}
        )

    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert pointers(response.json()) == ["#/face_embedding"]
    # The privacy rule (ADR-0007): the refused value is nowhere in the answer.
    assert FACE_EMBEDDING not in response.text


@pytest.mark.asyncio
async def test_a_confidence_out_of_range_points_to_the_field() -> None:
    async with client() as http:
        response = await http.post(
            "/events", json={**VALID_DETECTION, "confidence": 1.5}
        )

    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert pointers(response.json()) == ["#/confidence"]


@pytest.mark.asyncio
async def test_problem_details_have_the_standard_members() -> None:
    # RFC 9457: every problem has a type, a title and the status, repeated in the body.
    async with client() as http:
        response = await http.post(
            "/events", json={**VALID_DETECTION, "confidence": 1.5}
        )

    body = response.json()
    assert body["status"] == 422
    assert body["title"]
    assert body["type"]


# TODO (your spec refinement): add the scenario "two unknown fields are both named"
# to the spec first, then write its test here, named after it:
#   test_two_unknown_fields_are_both_named
# Send face_embedding AND plate_number in one detection. Both pointers, one response.
@pytest.mark.asyncio
async def test_two_unknown_fields_are_both_named() -> None:
    PLATE_NUMBER = "wild rose county"
    async with client() as http:
        response = await http.post(
            "/events",
            json={
                **VALID_DETECTION,
                "face_embedding": FACE_EMBEDDING,
                "plate_number": PLATE_NUMBER,
            },
        )

    body = response.json()
    assert body["status"] == 422
    assert response.headers["content-type"] == "application/problem+json"
    assert pointers(body) == ["#/face_embedding", "#/plate_number"]
    assert FACE_EMBEDDING not in response.text
    assert PLATE_NUMBER not in response.text


# --- Day 004 · Challenge A: refused fields are logged without their values ---
# Scenarios: openspec/changes/log-rejected-fields-safely/specs/event-ingest/spec.md
# `caplog` is a pytest fixture: ask for it as a parameter, and pytest hands you a
# notebook of every log record written during the test (caplog.records).


def rejection_logs(caplog: pytest.LogCaptureFixture) -> list[Any]:
    """The log records whose message is 'detection_rejected'."""
    return [r for r in caplog.records if r.getMessage() == "detection_rejected"]


@pytest.mark.asyncio
async def test_an_identity_attribute_is_logged_without_its_value(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level("WARNING")  # capture WARNING and above
    async with client() as http:
        await http.post(
            "/events", json={**VALID_DETECTION, "face_embedding": FACE_EMBEDDING}
        )

    logs = rejection_logs(caplog)
    assert len(logs) == 1  # exactly one record, not one per error
    assert logs[0].levelname == "WARNING"
    assert vars(logs[0])["refused_fields"] == ["face_embedding"]
    # The privacy rule (ADR-0007): the value is in NO record, in any attribute.
    # caplog.text only holds the formatted messages, so check every attribute.
    for record in caplog.records:
        assert FACE_EMBEDDING not in repr(vars(record))


# TODO (your spec refinement first, then this test):
#   test_two_unknown_fields_are_named_in_one_log_record
# Send face_embedding AND plate_number. One record, both names, no values.
@pytest.mark.asyncio
async def test_two_unknown_fields_are_named_in_one_log_record(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level("WARNING")  # capture WARNING and above
    async with client() as http:
        await http.post(
            "/events",
            json={
                **VALID_DETECTION,
                "face_embedding": FACE_EMBEDDING,
                "vehicle_speed": VEHICLE_SPEED,
            },
        )

    logs = rejection_logs(caplog)
    assert len(logs) == 1  # exactly one record, not one per error
    assert logs[0].levelname == "WARNING"
    assert vars(logs[0])["refused_fields"] == ["face_embedding", "vehicle_speed"]
    # The privacy rule (ADR-0007): the value is in NO record, in any attribute.
    # caplog.text only holds the formatted messages, so check every attribute.
    for record in caplog.records:
        assert FACE_EMBEDDING not in repr(vars(record))
        assert VEHICLE_SPEED not in repr(vars(record))


# --- Day 006 · Challenge A: the 202 answer names the detection's event ---
# Scenarios: openspec/changes/return-the-accepted-event-id/specs/event-ingest/spec.md
# Day 003's test above checks only the status code, so the body could be anything.
# These check the WHOLE body with ==: a missing, extra or misspelled key fails.


@pytest.mark.asyncio
async def test_the_accepted_answer_names_the_detections_event_id() -> None:
    async with client() as http:
        response = await http.post("/events", json=VALID_DETECTION)

    assert response.status_code == 202
    assert response.headers["content-type"] == "application/json"
    assert response.json() == {"event_id": VALID_DETECTION["event_id"]}


@pytest.mark.asyncio
async def test_each_detection_gets_its_own_event_id_back() -> None:
    SECOND_EVENT_ID = "be7bb6cb-ff47-49c6-a134-92590c5c8bbb"
    async with client() as http:
        response_first = await http.post("/events", json=VALID_DETECTION)
        response_second = await http.post(
            "/events", json={**VALID_DETECTION, "event_id": SECOND_EVENT_ID}
        )

    assert response_first.status_code == 202
    assert response_first.headers["content-type"] == "application/json"
    assert response_first.json() == {"event_id": VALID_DETECTION["event_id"]}

    assert response_second.status_code == 202
    assert response_second.headers["content-type"] == "application/json"
    assert response_second.json() == {"event_id": SECOND_EVENT_ID}


# --- Day 008 · Challenge A: the rejection log names only unknown fields ---
# Scenarios: openspec/changes/log-only-unknown-fields/specs/event-ingest/spec.md
@pytest.mark.asyncio
async def test_an_invalid_value_writes_no_rejection_log(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level("WARNING")  # capture WARNING and above
    async with client() as http:
        response = await http.post(
            "/events",
            json={**VALID_DETECTION, "confidence": CONFIDENCE_OUT_OF_RANGE},
        )

    assert response.status_code == 422
    logs = rejection_logs(caplog)
    assert logs == []


@pytest.mark.asyncio
async def test_only_the_unknown_fields_are_named(
    caplog: pytest.LogCaptureFixture,
) -> None:
    caplog.set_level("WARNING")  # capture WARNING and above
    async with client() as http:
        response = await http.post(
            "/events",
            json={
                **VALID_DETECTION,
                "face_embedding": FACE_EMBEDDING,
                "confidence": CONFIDENCE_OUT_OF_RANGE,
                "vehicle_speed": VEHICLE_SPEED,
            },
        )

    assert response.status_code == 422
    logs = rejection_logs(caplog)
    assert len(logs) == 1  # exactly one record, not one per error
    assert logs[0].levelname == "WARNING"
    assert vars(logs[0])["refused_fields"] == ["face_embedding", "vehicle_speed"]
    # The privacy rule (ADR-0007): the value is in NO record, in any attribute.
    # caplog.text only holds the formatted messages, so check every attribute.
    for record in caplog.records:
        assert FACE_EMBEDDING not in repr(vars(record))
        assert VEHICLE_SPEED not in repr(vars(record))
