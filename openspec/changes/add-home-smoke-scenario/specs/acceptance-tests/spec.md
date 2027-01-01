## ADDED Requirements

### Requirement: User-visible scenarios run end to end
The e2e suite SHALL run user-visible spec scenarios as Gherkin scenarios with the same name, in a real browser, against a running dashboard. A scenario SHALL check what the user reads (roles and text), not how the page is built.

#### Scenario: the home page's unreachable scenario runs in the smoke suite
- **GIVEN** the dashboard spec scenario "the home page shows ingest-api as unavailable when it can't be reached"
- **WHEN** the e2e suite runs the scenarios tagged `TODO(you): the tag that runs on every PR (ADR-0014)`
- **THEN** that scenario runs once, in Chromium
- **AND** it fails when the status labelled `ingest-api` shows anything other than "Unavailable"
