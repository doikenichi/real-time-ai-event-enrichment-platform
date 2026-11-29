## Why

The dev container may mount the checkout under a different owner, causing Git commands to fail on startup.

## What Changes

- Register the mounted checkout with Git during container creation and startup.

## Impact

- Git configuration for the dev-container user.
