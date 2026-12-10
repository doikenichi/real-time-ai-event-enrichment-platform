## MODIFIED Requirements

### Requirement: Accept camera detections
The service SHALL expose `POST /events`, which accepts one `CameraDetection` as a JSON body and answers `202 Accepted`. The answer's JSON body SHALL have exactly one member, `event_id`, holding the accepted detection's own `event_id`.

#### Scenario: a valid detection is accepted
- **GIVEN** the back-door camera's detection of a person at 02:14:05 Alberta time
- **WHEN** it is sent to `POST /events`
- **THEN** the service answers `202`

#### Scenario: the accepted answer names the detection's event id
- **GIVEN** the back-door camera's detection with event id `6f1c2a4e-8b0d-4a51-9d3e-2c7f0e9b1a42`
- **WHEN** it is sent to `POST /events`
- **THEN** the service answers `202` with `application/json`
- **AND** the body is exactly `{"event_id": "6f1c2a4e-8b0d-4a51-9d3e-2c7f0e9b1a42"}`

<!-- TODO (learner, Day 006): add the scenario "each detection gets its own event id back":
     a second detection, with a different event id, gets that id back, so the answer
     can't be a fixed value. Then run: openspec validate return-the-accepted-event-id --strict -->
