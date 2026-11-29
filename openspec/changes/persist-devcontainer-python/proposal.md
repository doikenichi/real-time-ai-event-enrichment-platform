## Why
The workspace can outlive the Python runtime installed in the container, leaving the interpreter selected by the editor unavailable.

## What Changes
- Persist uv-managed Python in a per-dev-container volume.
- Sync the workspace against that interpreter during container setup.

## Impact
- Affects development container setup and editor startup.
