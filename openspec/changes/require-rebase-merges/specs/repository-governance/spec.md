## ADDED Requirements

### Requirement: Rebase merges only
The default branch SHALL accept pull requests only through rebase merges, enforced both by the repository merge settings and by the default-branch ruleset, so that every TDD commit reaches the default branch unchanged.

#### Scenario: only rebase merging is offered
- **GIVEN** the repository settings
- **WHEN** they are read
- **THEN** rebase merging is allowed, and squash merging and merge commits are disabled

#### Scenario: the ruleset allows only rebase merges
- **GIVEN** the active rules on the default branch
- **WHEN** the `pull_request` rule is read
- **THEN** its allowed merge methods are exactly `rebase`

<!-- TODO (learner): add the scenario that proves the ruleset in git matches the one on GitHub
     (hint: what should `.github/rulesets/protect-main.json` say about merge methods?).
     Then run: openspec validate require-rebase-merges --strict -->
