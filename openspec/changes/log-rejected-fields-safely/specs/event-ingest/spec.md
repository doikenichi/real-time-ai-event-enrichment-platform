## ADDED Requirements

### Requirement: Refused fields are logged without their values
When a detection has fields the schema doesn't define, the service SHALL write one warning log that names the refused fields. No log record MUST ever contain a refused field's value (ADR-0007).

#### Scenario: an identity attribute is logged without its value
- **GIVEN** a detection that also has `face_embedding` set to `"0.12,0.98,0.33"`
- **WHEN** it is sent to `POST /events`
- **THEN** one warning log names `face_embedding` as refused
- **AND** the text `0.12,0.98,0.33` appears in no log record

<!-- TODO (learner, Day 004): add the scenario for a detection with two unknown fields.
     Are both named in one log line? -->
#### Scenario: two unknown fields are named in one log record
- **GIVEN** a detection that also has `face_embedding` set to `"0.12,0.98,0.33"` and `vehicle_speed` set to `60 km/h`
- **WHEN** it is sent to `POST /events`
- **THEN** one warning log names `face_embedding` and `vehicle_speed` as refused
- **AND** the text `0.12,0.98,0.33` and `60 km/h` appears in no log record