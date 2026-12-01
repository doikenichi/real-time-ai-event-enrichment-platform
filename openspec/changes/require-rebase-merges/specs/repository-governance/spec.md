## ADDED Requirements

### Requirement: Rebase merges only
The default branch SHALL accept pull requests only through rebase merges, enforced both by the repository merge settings and by the default-branch ruleset, so that every TDD commit reaches the default branch unchanged.

#### Scenario: only rebase merging is offered
- **GIVEN** the repository settings
- **WHEN** they are read
- **THEN** rebase merging is allowed
- **AND** squash merging is disabled
- **AND** merge commits are disabled

#### Scenario: the ruleset allows only rebase merges
- **GIVEN** the active rules on the default branch
- **WHEN** the `pull_request` rule is read
- **THEN** its allowed merge methods are exactly `rebase`

#### Scenario: the local ruleset file declares only rebase merges
- **GIVEN** `.github/rulesets/protect-main.json`
- **WHEN** the `pull_request` rule is read
- **THEN** its `allowed_merge_methods` list contains exactly `rebase`
