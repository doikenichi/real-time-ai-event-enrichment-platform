## Why

On Windows, Git checked out devcontainer shell scripts with CRLF endings. Bash then rejected `set -euo pipefail`, stopping `postCreateCommand` before setup completed.

## What changes

- Require LF endings for shell scripts in Git checkouts.
- Check the devcontainer scripts' working-tree line endings in a regression test.

## Impact

Devcontainer setup and repository file attributes. No runtime or API contract changes.
