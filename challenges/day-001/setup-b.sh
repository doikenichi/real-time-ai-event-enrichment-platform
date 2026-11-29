#!/usr/bin/env bash
# Day 001 · Challenge B setup: creates the Next.js dashboard with Vitest, Testing Library,
# Oxlint and Oxfmt (ADR-0012), and copies in the failing tests. Setup isn't the lesson, so it's scripted.
# Run from the repo root, inside the dev container:  bash challenges/day-001/setup-b.sh
set -euo pipefail
CDPATH= cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.."

if [ ! -f pnpm-workspace.yaml ]; then
  printf 'packages:\n  - "web/*"\n' > pnpm-workspace.yaml
fi
# Packages whose install scripts stay switched off (what create-next-app chooses)
if ! grep -q '^allowBuilds:' pnpm-workspace.yaml; then
  printf 'allowBuilds:\n  sharp: false\n  unrs-resolver: false\n' >> pnpm-workspace.yaml
fi

if [ ! -d web/dashboard ]; then
  mkdir -p web  # create-next-app reports a missing parent folder as "not writable"
  pnpm create next-app@latest web/dashboard --ts --app --eslint --use-pnpm \
    --no-tailwind --no-src-dir --import-alias "@/*" --yes
fi

# One workspace, one lockfile, both at the repo root: drop the ones the generator makes in the app
rm -f web/dashboard/pnpm-workspace.yaml web/dashboard/pnpm-lock.yaml

cd web/dashboard
# Latest releases (types for Node follow .nvmrc), not the older majors the generator pins
pnpm add next@latest react@latest react-dom@latest
pnpm add -D typescript@latest @types/node@^26 @types/react@latest @types/react-dom@latest \
  vitest@latest @vitejs/plugin-react@latest jsdom@latest @testing-library/react@latest @testing-library/dom@latest

# Oxlint and Oxfmt replace the generator's ESLint (ADR-0012). Pinned exactly: upgrades are visible changes.
# One at a time, and only if listed: `pnpm remove` fails as a whole if any name is missing
for pkg in eslint eslint-config-next vite-tsconfig-paths; do
  if grep -q "\"$pkg\":" package.json; then pnpm remove "$pkg"; fi
done
rm -f eslint.config.mjs
pnpm add -D -E oxlint@latest oxlint-tsgolint@latest oxfmt@latest
pnpm pkg set scripts.test=vitest scripts.lint="oxlint --type-aware" \
  scripts.format=oxfmt "scripts['format:check']=oxfmt --check"

cat > .oxlintrc.json <<'JSON'
{
  "$schema": "./node_modules/oxlint/configuration_schema.json",
  "plugins": ["typescript", "react", "nextjs", "jsx-a11y", "import"],
  "categories": { "correctness": "error" },
  "rules": {
    "react/rules-of-hooks": "error",
    "react/exhaustive-deps": "warn",
    "react/no-unescaped-entities": "error",
    "typescript/no-explicit-any": "error"
  }
}
JSON
cat > .oxfmtrc.json <<'JSON'
{
  "$schema": "./node_modules/oxfmt/configuration_schema.json",
  "ignorePatterns": ["AGENTS.md"]
}
JSON

cat > vitest.config.mts <<'TS'
import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  resolve: { tsconfigPaths: true }, // understands the "@/..." imports
  plugins: [react()],
  test: {
    environment: "jsdom", // a fake browser, so components can render
    globals: true, // lets Testing Library clean up the page between tests
  },
});
TS

pnpm run format  # tidy what the generator wrote

mkdir -p __tests__ lib
cp ../../challenges/day-001/starter/web/dashboard/__tests__/service-status.test.tsx __tests__/
cp ../../challenges/day-001/starter/web/dashboard/lib/service-state.test.ts lib/   # drill B

cd ../..
echo
echo "Setup done. Start with drill B (challenges/day-001/drill-b.md), then run:  lab test b"
echo "Expected: an error that '../components/service-status' can't be found (that's red)."
echo 'Then commit it:       lab save "failing tests for service status"'
