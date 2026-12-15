"""Day 006 · Drill A: the 202 answer, as a type.

Each test is named after the drill's rule in
openspec/changes/return-the-accepted-event-id/proposal.md ("What changes", first line).
RED until `ingest_api.events.EventAccepted` exists.
"""

from uuid import UUID

import pytest
from ingest_api.events import EventAccepted
from pydantic import ValidationError

# The back-door camera's detection from journey J2: the camera made up this id itself.
BACK_DOOR_EVENT_ID = "6f1c2a4e-8b0d-4a51-9d3e-2c7f0e9b1a42"


def test_the_accepted_answer_turns_the_id_into_text() -> None:
    accepted = EventAccepted(event_id=UUID(BACK_DOOR_EVENT_ID))

    # mode="json": only types JSON has (a UUID becomes text): what goes on the wire.
    assert accepted.model_dump(mode="json") == {"event_id": BACK_DOOR_EVENT_ID}


# TODO (drill A, step 3): the other side of the rule. Write
#   test_the_accepted_answer_has_no_other_members
# An EventAccepted built with an extra member (for example camera_id="back-door")
# is refused, and the reason is "extra_forbidden". You've written this shape before
# (services/ingest-api/tests/test_events.py, test_identity_attributes_are_rejected).
def test_the_accepted_answer_has_no_other_members() -> None:
    with pytest.raises(ValidationError) as error:
        EventAccepted.model_validate(
            {"event_id": BACK_DOOR_EVENT_ID, "camera_id": "back-door"}
        )

    assert error.value.errors()[0]["type"] == "extra_forbidden"
