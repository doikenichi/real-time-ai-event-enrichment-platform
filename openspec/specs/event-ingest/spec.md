# event-ingest Specification

## Purpose

TBD - created by archiving change accept-camera-detections. Update Purpose after archive.

## Requirements

### Requirement: Accept camera detections
The service SHALL expose `POST /events`, which accepts one `CameraDetection` as a JSON body and answers `202 Accepted`.

#### Scenario: a valid detection is accepted
- **GIVEN** the back-door camera's detection of a person at 02:14:05 Alberta time
- **WHEN** it is sent to `POST /events`
- **THEN** the service answers `202`

### Requirement: Invalid detections get problem details without values
When a detection is invalid, the service SHALL answer `422` with RFC 9457 problem details (`application/problem+json`) whose `errors` list has one entry per problem, each with a JSON Pointer to the field and a reason. The response MUST NOT contain any value from the refused detection (ADR-0007).

#### Scenario: an identity attribute is refused without its value
- **GIVEN** a detection that also has `face_embedding` set to `"0.12,0.98,0.33"`
- **WHEN** it is sent to `POST /events`
- **THEN** the service answers `422` with `application/problem+json`
- **AND** one error points to `#/face_embedding`
- **AND** the text `0.12,0.98,0.33` appears nowhere in the response

#### Scenario: a confidence out of range points to the field
- **GIVEN** a detection with a confidence of `1.5`
- **WHEN** it is sent to `POST /events`
- **THEN** the service answers `422` with `application/problem+json`
- **AND** one error points to `#/confidence`

<!-- TODO (learner, Day 003): add the scenario "two unknown fields are both named".
     A detection with `face_embedding` AND `plate_number`: are both named in ONE response?
     Then run: openspec validate accept-camera-detections --strict -->
#### Scenario: two unknown fields are both named
- **GIVEN** a detection with face_embedding and plate_number
- **WHEN** it is sent to `POST /events`
- **THEN** the service answers `422` with `application/problem+json`
- **AND** one error points to `#/face_embedding` and another error points to `#/plate_number`
