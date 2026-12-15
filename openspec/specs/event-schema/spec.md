# event-schema Specification

## Purpose

Define the canonical structure of a camera detection event so that every
service in the platform shares the same vocabulary. The schema enforces the
privacy-by-design rule (ADR-0007): it names only what a camera can observe
about an object in a scene — label, confidence and timestamp — and explicitly
rejects any field that could identify a person or a vehicle.

## Requirements

### Requirement: Camera detection event
The platform SHALL represent one camera detection as a `CameraDetection` event with an `event_id` (UUID), a `camera_id`, a `label` (`person`, `vehicle`, `animal` or `package`), a `confidence` between 0 and 1 inclusive, and an `observed_at` timestamp.

#### Scenario: a valid detection is accepted
- **GIVEN** the back-door camera saw a person with confidence 0.91 at 02:14:05 Alberta time
- **WHEN** the detection is validated
- **THEN** it is accepted, with camera `back-door`, label `person` and confidence 0.91

#### Scenario: every label in the spec is accepted
- **GIVEN** the back-door camera saw a `person`, a `vehicle`, an `animal` or a `package`
- **WHEN** the detection is validated
- **THEN** it is accepted, with that label

#### Scenario: a confidence outside zero to one is rejected
- **GIVEN** a detection with a confidence of -0.1 or 1.5
- **WHEN** the detection is validated
- **THEN** it is rejected with a validation error

#### Scenario: a timestamp without a time zone is rejected
- **GIVEN** the back-door camera saw a person with confidence 0.91 at 2026-11-30T02:14:05
- **WHEN** the detection is validated
- **THEN** it is rejected, with error reason "timezone_aware"

#### Scenario: an unknown label is rejected
- **GIVEN** the back-door camera saw a banana with confidence 0.91 at 2026-11-30T02:14:05
- **WHEN** the detection is validated
- **THEN** it is rejected, with error reason "literal_error"

### Requirement: No identity attributes
A `CameraDetection` MUST NOT carry any attribute that identifies a person or a vehicle (ADR-0007). It SHALL refuse every field that its schema doesn't define.

#### Scenario: identity attributes are rejected
- **GIVEN** a detection that also has a `face_embedding`, `person_name` or `plate_number` field
- **WHEN** the detection is validated
- **THEN** it is rejected, and the reason is that the extra field isn't allowed (`extra_forbidden`)
