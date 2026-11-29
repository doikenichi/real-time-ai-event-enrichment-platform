# ADR-0012: Oxlint and Oxfmt for TypeScript linting and formatting

- **Status:** accepted
- **Date:** 2026-11-29

## Context and problem
We want the latest LTS of every tool, or the latest stable release where there is no LTS line. For TypeScript that is 7.0.

The web app was generated with ESLint. Its TypeScript support comes from `typescript-eslint` (8.74.0), which refuses to run on TypeScript 7.0: lint stops with an error. It also has no formatter.

Which linter and formatter should TypeScript code in this repo use?

## Decision drivers
- Works with TypeScript 7 without installing a second TypeScript.
- Keeps the React, React Hooks, Next.js and accessibility checks.
- Catches async mistakes, such as a promise nobody awaits.
- Free, open source and fast enough for pre-commit and CI.
- Clear messages for someone learning TypeScript.

## Considered options
1. **Oxlint (lint) and Oxfmt (format)**, both from the Oxc project.
2. **Biome** for both.
3. **ESLint and Prettier**, with TypeScript 6 installed beside TypeScript 7 for `typescript-eslint`.

| | Oxlint + Oxfmt | Biome | ESLint + Prettier |
|---|---|---|---|
| TypeScript 7 | native | does not use the compiler | needs TypeScript 6 as well |
| React and Next.js rules | built in | fewer | the reference set |
| Type-aware rules | 59 of 61 from `typescript-eslint` (project's figure) | own type inference, partial | all, on the TypeScript 6 API |
| Formatter | Oxfmt, beta | built in | Prettier |
| Tools to configure | two, one project | one | two, plus plugins |
| Maturity | linter 1.x; formatter 0.x | 2.x | most established |

### Trial
Run on a copy of `web/dashboard`, using one file with deliberate mistakes:

| Linter | Problems reported |
|---|---|
| Oxlint 1.95.0, type-aware, TypeScript 7.0.2 | 9 |
| ESLint 10.16.0 with `eslint-config-next`, TypeScript 5.9.3 | 8 |
| Biome 2.6.9, rules migrated from the ESLint config | 5 |

Oxlint reported the same 8 problems as ESLint, plus an un-awaited promise. This is a small test, not a benchmark: the Oxlint config was written by hand, with some rules switched on knowing what the file contained, and ESLint and Biome were not configured to look for un-awaited promises.

Oxfmt 0.80.0 with default settings would reformat one file of the current app (`app/page.tsx`).

## Decision outcome
**Option 1: Oxlint and Oxfmt.** It is the only option tried that runs natively on TypeScript 7 and still reported everything ESLint did in the trial.

- Lint: `oxlint --type-aware` (needs `oxlint-tsgolint`), configured in `.oxlintrc.json` with the `typescript`, `react`, `nextjs`, `jsx-a11y` and `import` plugins.
- Format: `oxfmt` to write, `oxfmt --check` in CI, configured in `.oxfmtrc.json`.
- Type checking stays with `tsc --noEmit`.
- Versions are pinned exactly, so a formatter upgrade is a visible change.
- Python is unaffected and keeps ruff.

## Consequences
**Good**
- TypeScript 7 with no aliasing workaround.
- Fewer packages than ESLint with its plugins.
- The repo gets a formatter.

**Bad**
- **Oxfmt is beta**, with no 1.0 release yet. This is an exception to the "latest LTS or stable" rule: its output or options may change between versions.
- Fewer people and projects use these tools than ESLint and Prettier, so there are fewer answers online and ESLint experience is not practised here.
- `create-next-app` sets up ESLint, so the setup script has to remove it and add Oxlint and Oxfmt.
- The automatic ESLint-to-Oxlint migration fails under TypeScript 7, so the config is maintained by hand.
- Rules that exist only as ESLint plugins are not available natively. ROADMAP's "eslint security rules" needs replacing: some equivalents exist (such as `no-eval`), but coverage has not been compared. CodeQL and Semgrep remain the planned security scans.

## Follow-up
- [x] `web/dashboard`: remove ESLint, add the new tools and config, set `lint`, `format` and `format:check` scripts, upgrade TypeScript to 7
- [x] `challenges/day-001/setup-b.sh` and its README
- [x] `.devcontainer/devcontainer.json`: replace the ESLint extension and formatter settings with the Oxc extension
- [x] `AGENTS.md`, `README.md`, `ROADMAP.md`: replace the ESLint mentions
- [ ] Check editor integration inside the dev container

## Revisit if
- Oxfmt causes churn or breaks on upgrade: use Prettier for formatting and keep Oxlint.
- We need a rule that only exists in ESLint.
- The learning goals or a target job call for ESLint practice.

## Sources
- [Oxc: type-aware linting is stable](https://oxc.rs/blog/2026-07-22-type-aware-linting-stable.html)
- [Oxlint type-aware linting](https://oxc.rs/docs/guide/usage/linter/type-aware)
- [Oxfmt beta announcement](https://oxc.rs/blog/2026-02-24-oxfmt-beta)
- [typescript-eslint: TypeScript 7 support](https://github.com/typescript-eslint/typescript-eslint/issues/10940)
