## ADDED Requirements

### Requirement: Home page shows every monitored service
The dashboard home page SHALL show a "Watchful" heading and one status indicator per monitored service. A service SHALL show the "unknown" words until its first readiness result arrives.

#### Scenario: the home page shows the status of every monitored service
- **GIVEN** `ingest-api` is the only monitored service, and no readiness result has arrived yet
- **WHEN** Maya opens the dashboard home page
- **THEN** she sees the heading "Watchful"
- **AND** a status labelled `ingest-api` shows the words for the unknown state

<!-- TODO (learner): add the scenario "the home page shows one status per monitored service"
     (no duplicates, none missing). Then run:
     openspec validate show-service-status-on-home --strict -->
#### Scenario: the home page shows one status per monitored service
- **GIVEN** there are at least two monitored service
- **WHEN** Maya opens the dashboard home page
- **THEN** she sees the heading "Watchful"
- **AND** a status for each service
- **AND** there is no duplicated service
- **AND** there is no missing service
