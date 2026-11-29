## ADDED Requirements

### Requirement: Locate the dashboard workspace independently of Git

The Challenge B setup script SHALL locate its workspace from its own location without changing Git trust settings.

#### Scenario: setup runs from outside a workspace that Git rejects

- **GIVEN** Git rejects the workspace because of its ownership
- **WHEN** the learner invokes the setup script by path from another directory
- **THEN** setup creates the dashboard workspace files in the correct checkout
