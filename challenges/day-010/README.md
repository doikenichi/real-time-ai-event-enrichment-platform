# Day 010 — The home page, checked by a robot

Phase 0 · total ≈ 25 min at your pace · one track (C), in two small parts

> **Start here.** Day 009's review: [`../day-009/REVIEW.md`](../day-009/REVIEW.md) (3 min, short on purpose).
> You asked for simpler, shorter texts. Today every file is short. One idea per step.
>
> **Loop:** warm-up (15 min at most) → `lab pull` → `lab start 010` → drill C → C → `lab finish` → **`lab feedback`**.
> Stuck 10 minutes? Open the next hint. 15 minutes? Write `feedback: step N` on the PR.
> **Want a class instead of reading?** In Claude Code, inside the repo, run `/lab-tutor`. The tutor starts the timer, explains each idea with the book link, practises the drill with you (you type), helps you fill in the feedback, and finishes the day. Interview practice: `/lab-tutor interview`.

| | What | Level | At your pace |
|---|---|---|---|
| Drill C | Write the scenario in plain words: [drill-c.md](drill-c.md) | 2 | ≈ 8 min |
| C | Make it run in a real browser: [guide-c.md](guide-c.md) | 2 | ≈ 15 min |

The setup is done for you: `tests/e2e` (Playwright and playwright-bdd), `lab test e2e`, `lab check e2e`.

---

## C — The home page's first e2e scenario

**What:** a test that opens the real home page in Chrome and checks what Maya reads, when ingest-api can't be reached.
**Why:** on Day 009 you checked the page by hand. A robot can now do one of those checks on every PR.
**Feature:** F2 (wave 1), journey J1: *Maya opens the dashboard and checks that everything is running.*
**Serves:** goal 2 (QA/SDET: Playwright BDD) and goal 4 (e2e and regression tests).
**Spec:** `openspec/changes/add-home-smoke-scenario/`. Your refinement: the tag (guide step 4).
**New concepts (2):** a Gherkin feature file and its step definitions; a web-first assertion.
**Book reference:** NodeDP (4th ed.), ch. 10, "Testing: Patterns and Best Practices", the end-to-end part.

### Concepts practised

**1. Feature file + step definitions** (industry term: **BDD with Gherkin**) · new
- **Simple words:** the test is written as sentences; each sentence is linked to a small function.
- **You'll hear:** *Given/When/Then*, *scenario*, *living documentation*, *step definition*, *Cucumber*.
- **Learn more:** [Gherkin reference (Cucumber)](https://cucumber.io/docs/gherkin/reference/) · [playwright-bdd](https://github.com/vitalets/playwright-bdd)

**2. An assertion that waits** (industry term: **web-first assertion**, **auto-retrying assertion**) · new
- **Simple words:** `toHaveText` checks again and again until the text matches, or 5 s pass. No sleeps.
- **Why here:** the page shows "Unknown" first, then the real state. A one-time check would be flaky.
- **Parallel:** Python and Kafka tests do the same with polling (`expect.poll`); it's how you test anything eventually consistent.
- **Learn more:** [Playwright: assertions](https://playwright.dev/docs/test-assertions) · [Playwright: best practices](https://playwright.dev/docs/best-practices)

**Review:** queries by role (`getByRole`, Day 002); break the code on purpose (Day 008).

**Industry standard:**
- [Playwright best practices](https://playwright.dev/docs/best-practices): test what the user sees; prefer user-facing locators such as roles.
- [Next.js: testing with Playwright](https://nextjs.org/docs/app/guides/testing/playwright): Playwright starts the app with `webServer`; Next.js recommends the production build for CI (our CircleCI step, later).
- [Playwright: web server](https://playwright.dev/docs/test-webserver): how the run starts the dashboard on port 3100.

**Compared with:** Cypress (one browser tab at a time, its own runner) and Cucumber.js (a separate runner). ADR-0014 picked Playwright + playwright-bdd: one runner for web, API and events.

**Done when:**
```bash
bash challenges/day-010/check.sh c     # all "ok", including "lab test e2e @smoke passes"
```

---

## Interview drill (optional, 5 min) · full stack
> **Your page shows a placeholder first, then the real data from a slow service. How do you write an e2e test for it that is never flaky?**

Hint: what does the test wait for? What does it never do? Write your answer in `docs/interview/README.md`.

**Coming next:** the healthy scenario (the suite starts ingest-api too), then `CameraHeartbeat` v1 (A). The first CircleCI pipeline needs a free CircleCI account (sign in with GitHub) when you have 5 minutes.

**When you stop:** `lab feedback` (2 min). Say how long the warm-up took.
