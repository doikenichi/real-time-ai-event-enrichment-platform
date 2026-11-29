## ADDED Requirements

### Requirement: Restore the workspace interpreter on container creation
The development container SHALL provide a runnable workspace interpreter after initial setup and after rebuilds.

#### Scenario: A rebuilt container opens with a runnable interpreter
- **GIVEN** a Python workspace with a stale virtual environment from an earlier container
- **WHEN** the development container is rebuilt
- **THEN** setup SHALL sync the workspace against the uv-managed Python version selected by the project
- **AND** that runtime SHALL be stored in a volume that survives container rebuilds
- **AND** editor startup SHALL wait for setup to finish

### Requirement: Keep the git identity and GitHub login across rebuilds
The development container SHALL let the developer commit after a rebuild without configuring git again, using only the GitHub noreply address when it sets one.

#### Scenario: The identity is set from the GitHub login
- **GIVEN** a repository with no git identity and a logged-in GitHub CLI
- **WHEN** the identity setup runs
- **THEN** it SHALL store the name and noreply address in the repository configuration

#### Scenario: An existing identity is kept
- **GIVEN** a repository that already has a git identity
- **WHEN** the identity setup runs
- **THEN** it SHALL leave the identity unchanged

#### Scenario: No GitHub login yet
- **GIVEN** a repository with no git identity and no GitHub login
- **WHEN** the identity setup runs
- **THEN** it SHALL succeed, set nothing and say how to log in

#### Scenario: Mounted volumes are writable by the developer
- **GIVEN** a volume mounted below the developer's home folder
- **WHEN** setup runs
- **THEN** the mount point and its parent folders SHALL be owned by the developer
