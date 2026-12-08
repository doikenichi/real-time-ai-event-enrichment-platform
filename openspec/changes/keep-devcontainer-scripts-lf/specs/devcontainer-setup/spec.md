## ADDED Requirements

### Requirement: Shell scripts run in a Windows checkout

The repository SHALL check out devcontainer shell scripts with LF line endings so Bash can run lifecycle commands.

#### Scenario: Devcontainer scripts use LF endings

- **GIVEN** the repository is checked out on Windows
- **WHEN** the devcontainer runs its shell lifecycle commands
- **THEN** those scripts have LF line endings
- **AND** Bash can parse their startup options
