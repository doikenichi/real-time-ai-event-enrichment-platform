#!/usr/bin/env bash
# Sets the git identity for this repository from the GitHub login, if it has none yet. It goes in
# .git/config, which lives in the workspace and so survives rebuilds. Only the GitHub noreply
# address is used, so commits never expose a private email. Safe to run any number of times.
set -euo pipefail

if git config user.email >/dev/null && git config user.name >/dev/null; then
  exit 0
fi

if ! gh auth status >/dev/null 2>&1; then
  echo "No git identity yet. Run: gh auth login && bash .devcontainer/git-identity.sh"
  exit 0
fi

email="$(gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"')"
name="$(gh api user --jq '.name // .login')"
git config --local user.email "$email"
git config --local user.name "$name"
echo "Git identity set for this repository: $name <$email>"
