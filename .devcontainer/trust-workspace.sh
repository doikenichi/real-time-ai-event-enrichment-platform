#!/usr/bin/env bash
set -euo pipefail

# The workspace mount can have a different owner from the container user.
workspace_dir="$(pwd -P)"
if ! git config --global --fixed-value --get-all safe.directory "$workspace_dir" >/dev/null; then
  git config --global --add safe.directory "$workspace_dir"
fi
