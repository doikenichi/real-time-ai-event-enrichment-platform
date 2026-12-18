# event-ingest Specification

## Purpose

Provide a secure, privacy-preserving HTTP entry point for camera detections.
The service accepts one `CameraDetection` per request, validates it against the
schema, and rejects any detection that carries identity attributes (face
embeddings, licence plates, person names) without ever echoing their values in
responses or logs, in line with ADR-0007.

## Requirements

### Requirement: Accept camera detections

The service SHALL expose `POST /events`, which accepts one `CameraDetection` as
a JSON body and answers `202 Accepted`. The answer's JSON body SHALL have
exactly one member, `event_id`, holding the accepted detection's own `event_id`.

#### Scenario: a valid detection is accepted

- **GIVEN** the back-door camera's detection of a person at 02:14:05 Alberta
  time
- **WHEN** it is sent to `POST /events`
- **THEN** the service answers `202`

#### Scenario: the accepted answer names the detection's event id

- **GIVEN** the back-door camera's detection with event id
  `6f1c2a4e-8b0d-4a51-9d3e-2c7f0e9b1a42`
- **WHEN** it is sent to `POST /events`
- **THEN** the service answers `202` with `application/json`
- **AND** the body is exactly
  `{"event_id": "6f1c2a4e-8b0d-4a51-9d3e-2c7f0e9b1a42"}`

#### Scenario: each detection gets its own event id back

- **GIVEN** the back-door camera's detection with event id
  `6f1c2a4e-8b0d-4a51-9d3e-2c7f0e9b1a42`
- **AND** the back-door camera's detection with event id
  `be7bb6cb-ff47-49c6-a134-92590c5c8bbb`
- **WHEN** both detections are sent to `POST /events`
- **THEN** the service answers `202` with `application/json` for both detections
- **AND** the body is exactly
  `{"event_id": "6f1c2a4e-8b0d-4a51-9d3e-2c7f0e9b1a42"}` for event id
  `6f1c2a4e-8b0d-4a51-9d3e-2c7f0e9b1a42`
- **AND** the body is exactly
  `{"event_id": "be7bb6cb-ff47-49c6-a134-92590c5c8bbb"}` for event id
  `be7bb6cb-ff47-49c6-a134-92590c5c8bbb`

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

#### Scenario: two unknown fields are both named
- **GIVEN** a detection with face_embedding and plate_number
- **WHEN** it is sent to `POST /events`
- **THEN** the service answers `422` with `application/problem+json`
- **AND** one error points to `#/face_embedding` and another error points to `#/plate_number`

### Requirement: Refused fields are logged without their values

When a detection has fields the schema doesn't define, the service SHALL write
one warning log that names the refused fields, and only those. No log record
MUST ever contain a refused field's value (ADR-0007). A detection whose only
problems are in fields the schema defines SHALL NOT write that warning.

#### Scenario: an identity attribute is logged without its value

- **GIVEN** a detection that also has `face_embedding` set to `"0.12,0.98,0.33"`
- **WHEN** it is sent to `POST /events`
- **THEN** one warning log names `face_embedding` as refused
- **AND** the text `0.12,0.98,0.33` appears in no log record

#### Scenario: two unknown fields are named in one log record

- **GIVEN** a detection that also has `face_embedding` set to `"0.12,0.98,0.33"`
  and `vehicle_speed` set to `60 km/h`
- **WHEN** it is sent to `POST /events`
- **THEN** one warning log names `face_embedding` and `vehicle_speed` as refused
- **AND** the text `0.12,0.98,0.33` and `60 km/h` appears in no log record

#### Scenario: an invalid value writes no rejection log

- **GIVEN** a detection whose `confidence` is `1.5`, and no unknown field
- **WHEN** it is sent to `POST /events`
- **THEN** the answer is `422`
- **AND** no log record says `detection_rejected`

#### Scenario: only the unknown fields are named

- **GIVEN** a detection that also has `face_embedding`, `vehicle_speed`, and
  whose `confidence` is `1.5`
- **WHEN** it is sent to `POST /events`
- **THEN** one warning log names `face_embedding` and `vehicle_speed` as refused
- **AND** no log record names `confidence` as refused
