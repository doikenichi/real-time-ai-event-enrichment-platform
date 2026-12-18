# dashboard-status Specification

## Purpose

Give operators an at-a-glance view of each service's readiness so they can
tell immediately whether the platform is healthy or needs attention. The dashboard
fetches every service's `/readyz` endpoint once per page visit and renders an accessible status
indicator — using text, not colour alone — that reflects the latest answer:
Healthy, Unavailable, or Unknown.

## Requirements

### Requirement: Service status indicator

The dashboard SHALL show each service's readiness as an accessible status
element (`role="status"`), labelled with the service name, with the state stated
in text and not conveyed by colour alone.

#### Scenario: shows the service as healthy when it is ready

- **GIVEN** the service `ingest-api` is ready
- **WHEN** the status indicator renders
- **THEN** a status labelled `ingest-api` shows the text "Healthy"

#### Scenario: shows the service as unavailable when it is not ready

- **GIVEN** the service `ingest-api` is not ready
- **WHEN** the status indicator renders
- **THEN** a status labelled `ingest-api` shows the text "Unavailable"

#### Scenario: shows the service as unavailable when it is unresponsive

- **GIVEN** the service `ingest-api` is unresponsive
- **WHEN** the status indicator renders
- **THEN** a status labelled `ingest-api` shows the text "Unavailable"

#### Scenario: shows the service as unknown before the first readiness result arrives

- **GIVEN** the service `ingest-api` have not yet replied
- **WHEN** the status indicator renders
- **THEN** a status labelled `ingest-api` shows the text "Unknown"

### Requirement: The state comes from the service's readiness answer

The dashboard SHALL derive a service's state from the HTTP status of its
`GET /readyz` answer: `200` means ready, a server error (`500`–`599`) means
unavailable, and any other status means unknown, because it isn't a readiness
answer.

#### Scenario: a ready answer shows the service as healthy

- **GIVEN** `ingest-api` answers `GET /readyz` with `200`
- **WHEN** the dashboard reads the answer
- **THEN** the service's state is ready

#### Scenario: a server error shows the service as unavailable

- **GIVEN** `ingest-api` answers `GET /readyz` with `503` (or any other status
  from `500` to `599`)
- **WHEN** the dashboard reads the answer
- **THEN** the service's state is unavailable

#### Scenario: an answer that isn't a readiness answer shows unknown

- **GIVEN** the address points at something that answers `404` (or any status
  outside `200` and `500`–`599`)
- **WHEN** the dashboard reads the answer
- **THEN** the service's state is unknown

### Requirement: The dashboard asks the service, with a time limit

The dashboard SHALL ask `<service address>/readyz`, giving up after
`READINESS_TIMEOUT_MS`, which MUST be longer than the service's own readiness
budget (0.8 s for `ingest-api`). When the request fails or times out, the
service's state SHALL be unavailable. It MUST NOT be shown as ready.

#### Scenario: the dashboard asks ingest-api's /readyz

- **GIVEN** `ingest-api`'s address is `http://ingest-api:8000`
- **WHEN** the dashboard checks its state
- **THEN** it asks `http://ingest-api:8000/readyz` once

#### Scenario: a ready ingest-api is shown as healthy

- **GIVEN** `ingest-api` answers `GET /readyz` with `200`
- **WHEN** the dashboard checks its state
- **THEN** the state is ready

#### Scenario: an ingest-api that doesn't answer in time is shown as unavailable

- **GIVEN** `ingest-api` doesn't answer before the dashboard's time limit
- **WHEN** the dashboard checks its state
- **THEN** the state is unavailable
- **AND** the request was given a time limit

#### Scenario: an ingest-api that can't be reached is shown as unavailable

- **GIVEN** nothing is listening at ingest-api's address
- **WHEN** the dashboard checks its state
- **THEN** the state is unavailable

### Requirement: The address of ingest-api is configuration

The dashboard SHALL read `ingest-api`'s address from the environment variable
`INGEST_API_URL`. When it is missing or blank, the dashboard SHALL use
`http://localhost:8000`, the address in the dev container.

#### Scenario: a configured address is used

- **GIVEN** `INGEST_API_URL` is `http://ingest-api:8000`
- **WHEN** the dashboard needs `ingest-api`'s address
- **THEN** it uses `http://ingest-api:8000`

#### Scenario: with no configured address, the local one is used

- **GIVEN** `INGEST_API_URL` isn't set
- **WHEN** the dashboard needs `ingest-api`'s address
- **THEN** it uses `http://localhost:8000`

#### Scenario: a blank configured address counts as not configured

- **GIVEN** `INGEST_API_URL` is empty, or holds only spaces
- **WHEN** the dashboard needs `ingest-api`'s address
- **THEN** it uses `http://localhost:8000`

### Requirement: The home page shows the real state

On every visit, the home page SHALL ask each monitored service for its state and
show the answer. It MUST NOT keep the visitor waiting for that answer: until it
arrives, the page shows the service as "Unknown".

#### Scenario: the home page shows ingest-api as healthy when it is ready

- **GIVEN** `ingest-api` is ready
- **WHEN** Maya opens the home page
- **THEN** the status labelled `ingest-api` shows "Healthy"

#### Scenario: the home page shows Unknown while it waits

- **GIVEN** `ingest-api` hasn't answered yet
- **WHEN** Maya opens the home page
- **THEN** the heading "Watchful" is already there
- **AND** the status labelled `ingest-api` shows "Unknown"

#### Scenario: the home page shows ingest-api as unavailable when it can't be reached

- **GIVEN** `ingest-api` can't be reached
- **WHEN** Maya opens the home page
- **THEN** the heading "Watchful" is already there
- **AND** the status labelled `ingest-api` shows "Unavailable"
