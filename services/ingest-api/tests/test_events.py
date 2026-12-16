"""Day 002 · Challenge A: tests for the event-schema spec.

Each test is named after a scenario in
openspec/changes/add-camera-detection-event/specs/event-schema/spec.md.
These tests are RED until you create `ingest_api.events.CameraDetection`.
"""

from typing import Any

import pytest
from ingest_api.events import CameraDetection
from pydantic import ValidationError

# One detection, as a simulated camera sends it (JSON, already parsed into a dict).
# 02:14 at Maya's back door, in Alberta time (UTC-6), from the J2 night-alert journey.
VALID_DETECTION: dict[str, Any] = {
    "event_id": "6f1c2a4e-8b0d-4a51-9d3e-2c7f0e9b1a42",
    "camera_id": "back-door",
    "label": "person",
    "confidence": 0.91,
    "observed_at": "2026-11-30T02:14:05-06:00",
}


def test_a_valid_detection_is_accepted() -> None:
    detection = CameraDetection.model_validate(VALID_DETECTION)

    assert detection.camera_id == "back-door"
    assert detection.label == "person"
    assert detection.confidence == 0.91


# parametrize runs the same test once per value: two tests from one function.
@pytest.mark.parametrize("confidence", [-0.1, 1.5])
def test_a_confidence_outside_zero_to_one_is_rejected(confidence: float) -> None:
    with pytest.raises(ValidationError):
        CameraDetection.model_validate({**VALID_DETECTION, "confidence": confidence})


# Privacy by design (ADR-0007): the event can't carry anything that identifies a person.
@pytest.mark.parametrize("attribute", ["face_embedding", "person_name", "plate_number"])
def test_identity_attributes_are_rejected(attribute: str) -> None:
    with pytest.raises(ValidationError) as error:
        CameraDetection.model_validate({**VALID_DETECTION, attribute: "anything"})

    # The reason must be "this field isn't allowed", not some other validation error.
    assert error.value.errors()[0]["type"] == "extra_forbidden"


# TODO (your spec refinement): add the scenario "a timestamp without a time zone is
# rejected" to the spec first, then write its test here, named after it.
# Why: cameras have skewed clocks and different zones (DDIA ch. 9). A time like
# "2026-11-30T02:14:05" with no offset can't be placed on one timeline.
def test_a_timestamp_without_a_time_zone_is_rejected() -> None:
    with pytest.raises(ValidationError) as error:
        CameraDetection.model_validate(
            {**VALID_DETECTION, "observed_at": "2026-11-30T02:14:05"}
        )
    assert error.value.errors()[0]["type"] == "timezone_aware"


@pytest.mark.parametrize("label", ["banana", "Person", ""])
def test_an_unknown_label_is_rejected(label: str) -> None:
    with pytest.raises(ValidationError) as error:
        CameraDetection.model_validate({**VALID_DETECTION, "label": label})

    # The reason must be "this field isn't allowed", not some other validation error.
    assert error.value.errors()[0]["type"] == "literal_error"


@pytest.mark.parametrize("label", ["person", "vehicle", "animal", "package"])
def test_every_label_in_the_spec_is_accepted(label: str) -> None:
    detection = CameraDetection.model_validate({**VALID_DETECTION, "label": label})

    assert detection.camera_id == "back-door"
    assert detection.label == label
    assert detection.confidence == 0.91


# --- Day 006 · Challenge C: bug #1 from the Day 005 session, as a regression test ---
# Scenarios: openspec/changes/limit-camera-id-length/specs/event-schema/spec.md
# Boundary values (drill B, Day 005): the last length inside each edge,
# and the first one outside.


@pytest.mark.parametrize("length", [1, 64])
def test_a_camera_id_of_1_to_64_characters_is_accepted(length: int) -> None:
    camera_id = "c" * length  # "c" * 3 == "ccc"

    detection = CameraDetection.model_validate(
        {**VALID_DETECTION, "camera_id": camera_id}
    )

    assert detection.camera_id == camera_id


# TODO (your spec refinement first, then this test):
#   test_a_camera_id_outside_1_to_64_characters_is_refused
# Lengths 0 and 65, each with its own reason (error["type"]). Parametrize over PAIRS:
# @pytest.mark.parametrize(("length", "reason"), [(..., "..."), (..., "...")])
@pytest.mark.parametrize(
    "length, error_code", [(0, "not_a_string"), (65, "string_too_long")]
)
def test_a_camera_id_outside_1_to_64_characters_is_refused(
    length: int, error_code: str
) -> None:
    camera_id = "c" * length  # "c" * 3 == "ccc"

    with pytest.raises(ValidationError) as error:
        CameraDetection.model_validate({**VALID_DETECTION, "camera_id": camera_id})

        assert error.value.errors()[0]["type"] == error_code
