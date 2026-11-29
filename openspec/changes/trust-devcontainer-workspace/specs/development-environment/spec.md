## ADDED Requirements

### Requirement: Trust the mounted checkout for the dev-container user

The dev container SHALL register the current checkout as an exact Git safe directory during creation and startup.

#### Scenario: container starts with a mounted checkout

- **GIVEN** the user's Git configuration does not trust the checkout
- **WHEN** the container runs its creation or startup hook
- **THEN** the checkout's physical path is trusted
- **AND** repeated runs do not add duplicate entries or trust other checkout paths
