# Learning path: from guided steps to compact instructions

The learner started this lab new to Python, TypeScript and TDD. Challenges start fully guided and become more independent as skills grow, so that the compact instructions of Day 001 become easy to follow.

## Scaffolding levels
Each track (A backend, B full stack, C cloud/DevOps/agents) has its own level in `.lab/state.json` → `learner.levels`.

| Level | Name | What a challenge gives | Example |
|---|---|---|---|
| **1** | Guided | a step-by-step guide: one new idea per step, an example on a *different* problem, "your turn", a command with the expected output, a commit, hints one at a time, a glossary | `challenges/day-001/guide-a.md` |
| **2** | Supported | numbered steps, each with a goal, a check and hints; examples only for ideas met for the first time | |
| **3** | Hinted | the goal, failing tests, the pattern to use, and collapsed hints | |
| **4** | Independent | the goal, the spec and the "done when" check; you design the tests | the compact part of Day 001's README |

**Moving up:** a track goes up one level after two challenges in a row reviewed as *done* with few or no hints. **Moving down:** after a challenge reviewed as *partial* or *not started* because the instructions were unclear, the track drops one level and the concept is practised again.

## Concept ladder
Each new concept is introduced once with a worked example, then practised until it's routine. The mentor updates this table in every review. A challenge introduces at most **two** new concepts.

| Concept | Track | Introduced | Practised | Status |
|---|---|---|---|---|
| Red → green → refactor | A, B, C | day 001 | 8 (day 008 drill A and A) | practising → nearly routine (red commits first on days 006, 007 and 008; day 008: a too-clever first green, caught by the next test) |
| Reading a failing test and its error | A, B | day 001 | 3 (day 003) | practising (no hints on day 003) |
| Python functions and type hints | A | day 001 | 2 (day 003) | practising |
| FastAPI routes and the app factory | A | day 001 | 2 (day 002 liveness, day 003 POST) | practising |
| async / await | A | day 001 | 2 (day 002, day 003) | practising |
| Dependency injection (passing collaborators in) | A, B | day 001 | 3 (day 005 B in TypeScript) | practising (day 005: stuck at the TypeScript step, clarity 2; again in day 007 B) |
| Concurrency with `asyncio.gather` / `TaskGroup` | A | day 001 | 1 (day 002) | practising (adopted `TaskGroup` from the review) |
| Timeouts with `asyncio.timeout` | A | day 001 | 0 | applied without help |
| HTTP status codes and problem details | A | day 001 | 3 (day 003) | practising (one `problem()` builder; the `/readyz` 200 body still has problem fields) |
| ruff and mypy | A | day 001 | 2 (day 003) | practising |
| TypeScript types, union types, `Record` | B | day 001 | 3 (day 005 drill B) | practising (a union return type without help on day 005) |
| React components and props | B | day 001 | 1 (day 002) | practising; due in day 007 B |
| Testing Library queries by role | B | day 001 | 1 (day 002) | practising (used native `<output>`, beyond the guide) |
| GitHub rulesets and repo security settings | C | day 001 | 1 (day 002) | routine (two done, few hints) |
| A test proves the rule, not the symptom (regression tests, spies, asserting the reason) | A | day 002 | 4 (day 006 C) | practising (day 006 C: found by himself an assertion that could never run, inside the `pytest.raises` block) |
| Pydantic models, constraints, `Literal`, `AwareDatetime`, `extra="forbid"` | A | day 002 | 4 (day 006 drill A and C) | practising (no hints on day 006) |
| Typed arrays of objects | B | day 002 | 0 | applied (day 002); due in the next B |
| Rendering lists with `key`; testing a page | B | day 002 | 0 | applied (day 002, a `Set` for uniqueness); due in day 007 B |
| Reading API JSON with `jq` | C | day 002 | 0 | applied beyond the drill (day 002); due in the C-fix stretch |
| Declarative, idempotent apply (`PUT`) | C | day 002 | 0 | applied (day 002) |
| `pytest.mark.parametrize` | A | day 002 | 5 (day 006 C, over pairs) | routine |
| A POST route with a Pydantic body; `202 Accepted` | A | day 003 | 3 (day 006 A) | practising (the 202 body is now the real `event_id`) |
| Exception handlers; problem details that never echo input | A | day 003 | 1 (day 004 A) | practising (applied without hints; clarity 3: wanted a smaller example) |
| Test both sides of a rule (equivalence partitioning: allowed *and* refused values) | A, B | day 004 (drill A) | 6 (day 007 drill B, day 008 A) | practising (without help on days 006 and 007) |
| pytest `caplog`: asserting what was (and wasn't) logged | A | day 004 | 2 (day 008 A: a negative log test, and every record attribute checked for values) | practising (applied without help on day 008) |
| Structured logging: module logger, fixed message, `extra` fields, no PII | A | day 004 | 1 (day 008 A, only `extra_forbidden` fields) | practising |
| Exploratory sessions: charter, time box, tour, PROOF debrief | A, B, C | day 004 | 2 (day 009) | practising (day 009: 5 notes, full PROOF, bug → issue #34 → scenario name; add times to notes) |
| arc42 §8 cross-cutting concepts | A | day 004 | 0 | applied (day 004); test names in it must match the real tests |
| Test doubles passed in (dependency injection, `vi.fn` spies) in TypeScript | B | day 005 | 0 | applied with hints (day 005, stuck at step 2); due in the next B (day 007) |
| `async`/`await`, `fetch` and `AbortSignal.timeout` | B | day 005 | 0 | applied (day 005, with `cache: "no-store"`); due in the next B (day 007) |
| Boundary value analysis (the edges of a range) | A, B | day 005 (drill B) | 1 (day 006 C, string lengths) | applied without help (days 005 and 006) |
| Serializing a model for the wire (`model_dump(mode="json")`) | A | day 006 (drill A) | 1 (day 006 A, through the response model) | applied without help |
| A response model (the route's return type is a Pydantic model) | A | day 006 | 0 | applied without help (day 006) |
| String length constraints (`Field(min_length, max_length)`) | A | day 006 (C) | 0 | applied without help (day 006) |
| Contract files: OpenAPI responses and schemas | A | day 003 | 2 (day 007 A-fix, with a contract test) | practising (day 007: fixed in one commit, no hints) |
| Configuration from the environment (twelve-factor config, defaults) | B | day 007 (drill B) | 2 (day 009 B-fix) | practising (day 009: one setting per value, after reading the day 008 answer sheet) |
| An async Server Component | B | day 007 | 0 | new (day 007: done, clarity 1, stuck at step 3); build time vs request time (`connection()`) found by himself |
| A `<Suspense>` placeholder (fallback, streaming) | B | day 007 (part 2) | 0 | new (day 007: done, stuck at step 4) |
| Tautological tests; the test oracle is the spec; break the code on purpose (mutation testing by hand) | A, B | day 008 | 0 | applied (day 008: the address written out in the test; drill A's expected lists written out) |
| A list comprehension with a filter | A | day 008 (drill A) | 0 | applied without hints (day 008 drill A); wiring it into the handler was the hard part |
| Wiring a helper into its caller (the helper replaces the old value) | A | day 008 (A) | 0 | needs practice (day 008: the old list kept next to the helper in the first green) |
| Supermodel tour (judge only the surface) | C | day 009 | 0 | applied (day 009, clarity 1: the guide was too long) |
| Varying the environment: a dependency slow, not ready or down (fault injection by hand) | C | day 009 | 0 | needs practice (day 009: read a dependency's 503 as a dashboard timeout; explained in the review) |
| A refactor keeps the tests green (behaviour unchanged) | B | day 009 (B-fix) | 0 | applied (day 009: 28 green before and after) |
| Gherkin feature file and step definitions (BDD, playwright-bdd) | C | day 010 | 0 | new |
| Web-first assertion (auto-retrying `toHaveText`, no sleeps) | C | day 010 | 0 | new |

Statuses: **new** (seen once) → **practising** → **routine** (used without hints twice). Day 001 introduced more concepts than the limit, because it bootstraps everything; the next days repeat these before adding new ones.

## Drills, challenges and answer sheets
Each challenge comes in three parts:
1. **Concepts practised:** short cards with the idea in simple words, the industry term, related words you'll hear, and links to learn more.
2. **A practice drill** (`challenges/day-NNN/drill-<x>.md`): 5–15 minutes, the same ideas on a small, real piece of the product, such as the labels a component shows or a config file it applies. Do it first: the challenge reuses it, so the challenge gets shorter and the product moves forward.
3. **The challenge** itself, with its guide.

**Answer sheets** exist for both the drill and the challenge, but they're on a separate `answers` branch, never in your working folder, so you can't see them by accident. When you've tried (or been stuck for 15 minutes), read one on purpose:
```bash
lab answer drill-b        # the drill's answer, for the current day
lab answer b              # the challenge's answer
lab answer a 001          # a specific day
```
It asks "have you tried?" first, and adds a row to `.lab/data/answer_sheets.csv` saying you opened it, which counts as a hint in the review, not a failure.

## Warm-up in the chat (outside the 30 minutes)
The scheduled daily run ends with your warm-up, and you can run it any time in Claude Code with `/lab-warmup` (your personal skill `lab-warmup`), about 10–15 minutes:
1. **Review:** a quiz on 5–7 past concepts that are due (spaced repetition: about 1, 3, 7 and 21 days after you last used them), plus anything in `skills_to_reinforce` or missed in a recent warm-up.
2. **Preview:** flashcards for today's new concepts, and one "predict the outcome" question.

**Half lab, half books.** The quiz and the flashcards are split 50/50:
- **Lab half:** concepts from the challenges (the concept ladder and the day's new concept cards).
- **Book half:** the sections assigned in `docs/READING.md` ("Reading this week" and the book references of recent challenges), with spaced review of earlier assignments. Questions are paraphrased in Claude's own words; no passages are reproduced.

**Where the book half comes from**, best source first:
1. **Your own copies**, read only on your computer: in the repo, inside Claude Code (the CLI), run **`/lab-warmup`** for the whole warm-up, or **`/lab-warmup books`** for just the book half after the scheduled run. Claude Code reads only the assigned sections from your git-ignored copies in `docs/books/` (or the folder in `$LAB_BOOKS_DIR`), asks one question at a time and waits for your answer. Nothing from the books is committed or shared, and Claude writes only paraphrases (at most one short quote per book).
2. **Your reading notes** in `docs/reading-notes/` (your own words, so they're always fine to use).
3. **The free online editions:** Inference Engineering (baseten.co) and Architecture Patterns with Python (cosmicpython.com).
4. **General knowledge** of the assigned chapter's concepts, labelled "check against your copy", when none of the above is available, for example in the scheduled run before you've connected the folder.

Then start the timer with `lab start NNN`. The warm-up isn't counted in the lab's 30 minutes or in the pace factor.

**The warm-up is recorded** (ADR-0015), so each one builds on the last. Every question and card carries an id such as `[q3]` or `[f2]`, and each item is saved as a row in `.lab/data/warmup_items.csv` in the day's PR. After the warm-up, on your day branch (run `lab pull` first, so the mentor's warm-up items are there), tell it how it went in one line:

```bash
lab warmup missed q3 q5 unsure f2 correct rest   # or just `lab warmup` to go through the items one by one
```

or reply in the chat with the ids you missed. The next warm-up asks `python3 scripts/labdata.py due` which topics are due: a topic you got right waits longer each time (1, 3, 7, 21, then 60 days), and a topic you missed comes back the next day. For the warm-up to work well, every concept card's "Status" line must be up to date, and the concept ladder must record when each concept was last practised.

## Feedback and pace
Two sources tell the mentor how a day really went. The mentor uses them to size the next day.

All of it is kept as rows in CSV files in `.lab/data/` (ADR-0015): one row is added at a time and none is ever changed, and every new row is checked against the table's schema. A correction is a new row; the newest one wins. Run `lab data` to check the files yourself.

**0. The timer (no effort).** `lab start` and `lab stop` (or `lab finish`) add one row per session to `.lab/data/sessions.csv`. That's your real time, without tracking anything.

**1. Your manual input (wins when the two disagree).** When you stop for the day, run `lab feedback`. It asks, for each challenge: the status, a rough time (a range or "at least" is fine, in your own words too), difficulty (1–5), clarity (1–5), hints opened, where you got stuck, and what was wrong in the instructions; then, for the day, your energy, minutes on the warm-up and what you'd like more or less of. Press Enter to skip any question; an answer that doesn't fit (a difficulty of 7) is asked again. Two minutes is enough. The answers go into `.lab/data/feedback.csv` and are committed. If you're short on time, write one PR comment starting with `feedback:` instead.

**2. Metrics from your PRs.** In each review the mentor runs `python3 scripts/pace_report.py --pr <N> --day day-NNN` on the day's PRs. It measures:
- active minutes, from commit timestamps grouped into sessions (gaps over 45 minutes start a new session, and each session adds 15 minutes for the work before its first commit)
- minutes and commits per challenge, from the paths each commit touches
- TDD signals: test-only commits (red steps), and code commits without test changes
- friction signals: your edits to challenge files (usually a fix to the instructions), lint and type fix commits, and messages without the `day-NNN:` prefix

Commits can't see reading, thinking or setup time, so they undercount. Day 001 is the example: the commits show about 100 minutes for A, and you reported at least 2.5 hours.

**3. Calibration.** The mentor appends to `.lab/data/pace.csv`, one row per challenge per review, with the estimate, your reported minutes, the measured minutes and the ratio between them (**pace factor** = actual ÷ estimated, using your time when you gave it; for "at least N" use N, for a range use its middle). For the next day:
- the plan uses the **average pace factor of the last 3 days**: a step estimated at 10 minutes for an expert is planned as 10 × factor
- the day's total, at your pace, is about **30 minutes**, drills included. When that doesn't fit 3 challenges, the day has fewer: one guided challenge, or the first part of one, split where every test is green. B and C wait their turn. They're carried over, not dropped.
- a difficulty of 4–5 or a clarity of 1–2 on a challenge keeps that track's next challenge at the same size and level, with more examples
- every instruction error you found is fixed in the guide format, and listed in the review
- the factor is expected to fall over the weeks. When it reaches about 1.2, the day returns to 3 challenges.

## Going faster
Day 001's A took at least 2.5 hours against a 50-minute guided estimate. Most first-day time goes to things that aren't the lesson. Each fix below targets one of them, and the pace report shows whether it worked.

| Time sink | Fix | Metric that shows it |
|---|---|---|
| Typing long commands, and typos in them | `scripts/lab` (on your PATH as `lab` in the dev container): `lab test a`, `lab watch a`, `lab check a`, `lab save "…"` | fewer friction commits |
| Waiting for and re-running tests | `lab watch a` (or `b`) re-runs the tests on every save; keep it open in a second terminal | median minutes between commits |
| Lint and type errors at the end | the dev container formats and fixes on save, and shows type errors as you type | lint or type fix commits |
| Setup and boilerplate (workspace files, config, installs) | at levels 1–2 the mentor provides it, as a setup script or committed config; your time goes to the tests and the logic | minutes in commits that touch only config |
| Being stuck without knowing it | the timer (`lab start` / `lab stop`) and a rule: open a hint after **10 minutes** stuck, ask the AI tutor after **20** | time per step vs the guide's estimate |
| Reading too much | each guide starts with a 5-line **fast path**; read the full step only when the fast path isn't enough | |
| Git and PR wrangling | one loop: `lab start NNN` → work → `lab save` at each red and green → `lab finish`. When the mentor updates your day, `lab pull` | PRs and force pushes per day |
| Polishing | green is enough: make it pass, commit, then improve only if a refactor step asks | |

**Ask the AI tutor** (Claude Code or Codex, inside the dev container):
- "I'm on step N of guide-a. Explain the idea with a different example, don't give me the code."
- "Here's my error: … What does it mean, and where should I look?"
- "Review my change for step N against the guide. Point to problems, don't fix them."

**Metrics to watch over the weeks** (from `scripts/pace_report.py` and the timer): the pace factor going down toward about 1.2, the median minutes between commits going down, fewer friction signals, and fewer hints opened per challenge.

## When you're stuck
- Open hints one at a time.
- Ask Claude or Codex to explain a step without giving the code ("explain step 4, don't give me the code"). `AGENTS.md` tells them to coach, not solve.
- Or have a class: in Claude Code inside the repo, run `/lab-tutor`. It starts the timer, teaches today's concepts with the book link, practises the drill with you (you type the code), fills in `lab feedback` with you, and finishes the day. Parts on their own: `/lab-tutor drill c`, `/lab-tutor concept <name>`, `/lab-tutor book <book> <chapter>`, `/lab-tutor review`, `/lab-tutor interview [qa|fullstack|ml]` (a mock interview with coaching), `/lab-tutor feedback`, and `/lab-tutor start`, `stop` or `finish`.
- It's fine for a day to take two sessions. Unfinished work carries over to the next day.
