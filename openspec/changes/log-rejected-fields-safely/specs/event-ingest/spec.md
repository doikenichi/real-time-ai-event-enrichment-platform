## ADDED Requirements

### Requirement: Accept camera detections
The service SHALL expose `POST /events`, which accepts a `CameraDetection` and answers `202 Accepted`.

#### Scenario: a valid detection is accepted
- **GIVEN** the back-door camera's detection of a person at 02:14:05 Alberta time
- **WHEN** it is sent to `POST /events`
- **THEN** the service answers `202`

### Requirement: Refused fields are reported without their values
When a detection has fields the schema doesn't define, the service SHALL answer `422` with RFC 9457 problem details that name the refused fields, and SHALL write one warning log that names them. Neither the response nor the log MUST ever contain a refused field's value (ADR-0007).

#### Scenario: an identity attribute is refused and logged without its value
- **GIVEN** a detection that also has `face_embedding` set to `"0.12,0.98,0.33"`
- **WHEN** it is sent to `POST /events`
- **THEN** the service answers `422` with `application/problem+json`
- **AND** one warning log names `face_embedding` as refused
- **AND** the text `0.12,0.98,0.33` appears in neither the response nor the logs

<!-- TODO (learner, Day 003): add the scenario for a detection with two unknown fields.
     Are both named in one response and one log line? -->
