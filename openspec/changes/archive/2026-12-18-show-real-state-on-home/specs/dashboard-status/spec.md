## ADDED Requirements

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
