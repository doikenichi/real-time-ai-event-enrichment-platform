## ADDED Requirements

### Requirement: Carry the private library between machines outside git
The development container SHALL copy the git-ignored books and the book-library skill to and from private storage, and SHALL NOT delete any file while doing so.

#### Scenario: Push uploads only the books and the skill
- **GIVEN** a book folder holding PDF and HTML books, tracked source files and a virtual environment
- **WHEN** the developer pushes
- **THEN** only the PDF and HTML books and the skill SHALL be uploaded

#### Scenario: Pull restores the library on a new machine
- **GIVEN** a pushed library and a checkout without it
- **WHEN** the developer pulls
- **THEN** the books, the skill and the Claude Code skill link SHALL be present

#### Scenario: Sync never deletes files
- **GIVEN** a book that exists only in private storage
- **WHEN** the developer pushes
- **THEN** that book SHALL remain in private storage

#### Scenario: Pull keeps newer local work
- **GIVEN** a local skill file newer than the stored one
- **WHEN** the developer pulls
- **THEN** the local file SHALL be unchanged

#### Scenario: Setup continues when storage is not configured
- **GIVEN** a machine with no storage login
- **WHEN** container setup pulls the library
- **THEN** it SHALL succeed, copy nothing and say how to configure it

#### Scenario: Synced files stay out of git
- **GIVEN** the repository ignore rules
- **WHEN** books and the skill are pulled
- **THEN** git SHALL ignore every one of them
