#!/usr/bin/env bash
# Runs once when the dev container is created. Idempotent: safe to run again.
set -euo pipefail

bash .devcontainer/trust-workspace.sh

# Named volumes are created as root; give them to the dev user. Docker also creates the missing
# parents of a mount point as root, so fix those too (scripts/tests/test_devcontainer.py checks it).
sudo chown "$(id -u):$(id -g)" ~/.cache ~/.config ~/.local ~/.local/share
sudo chown -R "$(id -u):$(id -g)" ~/.claude ~/.codex ~/.cache/uv ~/.cache/ms-playwright ~/.config/gh ~/.config/rclone ~/.local/share/uv ~/.local/share/pnpm

# The `lab` helper on the PATH (scripts/lab: start, test, watch, check, save, stop, finish)
mkdir -p ~/.local/bin && ln -sf "$(pwd -P)/scripts/lab" ~/.local/bin/lab

# Named volumes are created as root; give them to the dev user.
sudo chown -R "$(id -u):$(id -g)" ~/.claude ~/.codex ~/.cache/uv ~/.local/share/pnpm 2>/dev/null || true

# Runtime versions come from the standard pin files, so host tools read the same ones:
#   .python-version → uv (and pyenv or mise on a host)
#   .nvmrc          → nvm (installed by the node feature; also fnm or mise on a host)
uv python install            # reads .python-version
uv python install 3.14       # only for the mypy editor extension's server (see devcontainer.json)
if [ -f pyproject.toml ]; then
  # Select the managed runtime explicitly to replace environments from earlier setups.
  workspace_python="$(uv python find --system)"
  uv sync --all-packages --python "$workspace_python"
fi
source "${NVM_DIR:-/usr/local/share/nvm}/nvm.sh" && nvm install && nvm alias default "$(cat .nvmrc)"

# The node feature installs pnpm only into the node version active when the image was built.
# `nvm install` just above switches the shell to the .nvmrc version, which starts with no
# globals of its own (nvm does not carry them over), so pnpm must be reinstalled here too.
# CLI tools pinned to the versions checked on 2026-12-08 (bump them through a PR)
npm install -g \
  pnpm@12.28.0 \
  @fission-ai/openspec@2.3.0 \
  @anthropic-ai/claude-code@2.1.337 \
  @openai/codex@0.175.0

# The devcontainer node:2 feature bakes an older node patch into PATH at image-build time.
# nvm install above switches to the latest 26.x, but PATH still points to the old bin dir.
# Symlink the global CLIs into ~/.local/bin (always on PATH) so they work in every shell.
npm_bin="$(npm root -g)/../../bin"
for cmd in openspec pnpm claude codex; do
  [ -f "$npm_bin/$cmd" ] && ln -sf "$npm_bin/$cmd" ~/.local/bin/"$cmd"
done

# OpenSpec tab completion. The home folder is recreated on rebuild, so install it every time.
openspec completion install bash
openspec completion install zsh

# Project dependencies, once the workspaces exist (Day 001 creates them)
if [ -f pyproject.toml ]; then uv sync --all-packages; fi
if [ -f pnpm-workspace.yaml ]; then pnpm install --frozen-lockfile; fi
bash .devcontainer/playwright-browsers.sh   # e2e browser, once tests/e2e exists (ADR-0014)
if [ -f .pre-commit-config.yaml ]; then uvx pre-commit install; fi

bash .devcontainer/git-identity.sh

# Private books and skill (git-ignored); a failed copy must not stop the container
bash scripts/books-sync pull --if-configured || echo "Books not synced; run scripts/books-sync pull later."

cat <<'MSG'

Dev container ready. First time on this machine only:
  gh auth login          # GitHub, then: bash .devcontainer/git-identity.sh
  claude                 # Claude Code: sign in with your Claude subscription
  codex login            # Codex: Sign in with ChatGPT (or: codex login --device-auth)
  rclone config          # optional: remote named "books", then: scripts/books-sync pull
Logins are kept in Docker volumes on this machine and survive rebuilds.
MSG
