#!/usr/bin/env bash
# Installs the browser the e2e suite uses (ADR-0014), plus the Linux packages it needs.
# The Playwright version comes from tests/e2e's lockfile, so the browser always matches it.
# Runs from post-create.sh; run it by hand after the e2e package is first added or upgraded:
#   bash .devcontainer/playwright-browsers.sh
# Browsers are kept in a Docker volume (~/.cache/ms-playwright), so a rebuild only reinstalls
# the Linux packages, not the browser download.
set -euo pipefail

if [ ! -f tests/e2e/package.json ]; then
  echo "No tests/e2e package yet; skipping Playwright browsers."
  exit 0
fi

# Chromium only for local work: fast to install and enough for TDD. CI can add Firefox and WebKit.
pnpm --dir tests/e2e exec playwright install --with-deps chromium
