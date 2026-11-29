## Why

Day 001 dashboard setup stops before scaffolding when Git rejects the dev container's workspace ownership.

## What Changes

- Locate the workspace relative to the setup script so setup can start even when Git rejects the mount.

## Impact

- Day 001 Challenge B setup and its regression check.
