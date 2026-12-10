## ADDED Requirements

### Requirement: A camera id is 1 to 64 characters
A `CameraDetection`'s `camera_id` SHALL be between 1 and 64 characters long, inclusive. A detection whose `camera_id` is shorter or longer SHALL be rejected, with a reason that says which limit it broke.

#### Scenario: a camera id of 1 to 64 characters is accepted
- **GIVEN** a detection whose camera id is 1 character, or 64 characters long
- **WHEN** the detection is validated
- **THEN** it is accepted, with that camera id

#### Scenario: a camera id longer than 64 characters is refused
- **GIVEN** a detection whose camera id is 65 characters long
- **WHEN** the detection is validated
- **THEN** it is rejected, with error reason "string_too_long"

<!-- TODO (learner, Day 006): add the scenario for an EMPTY camera id (0 characters):
     what is its reason? Then run: openspec validate limit-camera-id-length --strict -->
