# ADR-0015: Lab data as append-only CSV tables, validated against Table Schema

- **Status:** accepted
- **Date:** 2026-12-02

## Context and problem
The mentor sizes each day from how the earlier days went, and plans each warm-up from what earlier warm-ups asked. That history was spread over four formats:
- the timer's `challenges/day-NNN/sessions.log` (start and stop lines)
- the learner's `challenges/day-NNN/FEEDBACK.md` (a Markdown table and free text)
- the mentor's `.lab/pace.json` (nested JSON, rewritten each review)
- warm-ups, which weren't recorded at all: what was asked, and what the learner missed, was lost when the chat ended

None of it could be checked automatically, totals needed hand reading, and the JSON file invited rewriting history. The learner asked for one format: CSV, only ever appended, and validated against a schema.

## Considered options
1. **Keep the mixed formats.** Nothing to change; still unchecked and hard to query.
2. **JSON Lines with JSON Schema.** Typed and appendable, but harder to read and edit by hand, and spreadsheets don't open it.
3. **SQLite.** Real queries, but a binary file in git: no readable diffs, and merges are impossible.
4. **CSV with a Frictionless Table Schema per table, in a Data Package.** Plain text with one row per line, so diffs are readable and appending is natural. Opens in any spreadsheet. Table Schema is an open standard for describing CSV columns (types, required fields, allowed values, ranges, patterns, primary and foreign keys).

## Decision outcome
**Option 4.** The tables live in `.lab/data/`, described by `datapackage.json`, with one schema per table in `.lab/data/schemas/`:

| Table | One row per | Written by |
|---|---|---|
| `sessions.csv` | timer session | `lab stop`, `lab finish`, or the next `lab start` |
| `answer_sheets.csv` | answer sheet opened | `lab answer` |
| `feedback.csv` | challenge per day, plus a `day` row | `lab feedback` (questions with checked answers) |
| `pace.csv` | challenge per review | the mentor |
| `warmup_items.csv` | quiz question, flashcard or prediction | the mentor or the `lab-warmup` skill, when the warm-up is given |
| `warmup_results.csv` | result for an item | `lab warmup`, or the mentor from the learner's chat reply |

Rules:
- **Append only.** A correction is a new row with a later `recorded_at`; readers use the latest row per key. `scripts/labdata.py validate --base origin/main` fails if an earlier row was changed or removed. `.gitattributes` sets `merge=union` on these files, so local merges and rebases (`lab pull`) keep the rows from both sides instead of stopping on a conflict.
- **Validated on every write.** `scripts/labdata.py` appends a row only if the whole package is still valid afterwards; otherwise it leaves the file as it was and explains the problem, with the file, line and field.
- **Validator:** a small standard-library implementation of the Table Schema rules this repo uses, plus a few rules Table Schema can't express (a session can't stop before it starts; day-only fields belong on the `day` row). It has unit tests in `scripts/tests/test_labdata.py`. Because the descriptors are standard, the reference tool (`frictionless validate .lab/data/datapackage.json`) should be able to check the same files; it isn't a dependency.
- **Spaced repetition from data:** `scripts/labdata.py due` lists warm-up topics that are due. Each topic moves up a ladder of 1, 3, 7, 21 and 60 days when answered correctly, and back to 1 day when missed.
- **No book text:** `warmup_items.prompt` is a short paraphrase (at most 300 characters).
- Days 1–3 were migrated from the old files. Migrated rows say so (`closed_by=migrated`, or a note in `pace.csv`), and their times are the original files' commit times. The old files were removed; git history keeps them.

## Consequences
- The pace factor, timer minutes and due topics are computed, not copied by hand: `labdata.py pace`, `minutes` and `due`.
- Free text (where the learner got stuck, what was unclear) lives in CSV cells. That works, but long answers are less pleasant to read in a raw diff than in Markdown.
- A schema change is the one time earlier lines change. It's a migration in its own commit and PR: add the new column at the end of the schema and the header, with an empty value in old rows (expand), and fill it in from then on. The append-only check (`--base`) fails on purpose for that PR, and the PR says why. Removing a column waits until nothing reads it (contract), the same expand/contract rule as the databases (ADR-0006).
- The same idea, events appended to a log and current state derived from them, is what the platform does with Kafka. These tables are a small, local version of it.
