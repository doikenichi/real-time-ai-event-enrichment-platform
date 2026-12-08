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
