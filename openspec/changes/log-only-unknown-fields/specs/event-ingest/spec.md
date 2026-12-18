## MODIFIED Requirements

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
