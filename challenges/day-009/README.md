# Day 009 — The home page, through Maya's eyes

Phase 0 · Foundations (`ingest-api` and the dashboard tell the truth) · total time ≈ 28 min **at your pace** (the session at its 20-minute time box, the fix planned with a pace factor of 25.6)

> **Start here.** Day 008's review is in [`../day-008/REVIEW.md`](../day-008/REVIEW.md) (5 min to read). Everything is done, with red commits, and your spec refinement was exact. Day 008 still took about 137 minutes for a 28-minute plan, so today is **one time-boxed session plus one tiny fix**, and no new code concepts.
>
> **Loop:** warm-up first, **15 minutes at most** (Day 008's took 60: stop at 15 even mid-way), **then** `lab start 009` → C-explore → B-fix → `lab save "…"` → `lab finish`. When you stop, run **`lab feedback`** (2 min), and say how long the warm-up took.
>
> **Stuck for 10 minutes?** Open the next hint. **15 minutes?** Stop, write `feedback: step N` on the PR. Using an AI helper is fine: ask it to *explain* (*"explain step 2 of day-009 guide-c, don't do it for me"*), and say in `lab feedback` what it did for you.

| | Challenge | Drill | Level | At your pace |
|---|---|---|---|---|
| C-explore | Exploratory session: the live home page, Supermodel tour, persona Maya | — (a session has none) | 2 · [guide-c](guide-c.md) | 20 min, time-boxed |
| B-fix | One address setting, and a README that tells the truth | — | 1 (steps below) | 8 min |

**No drill today, on purpose:** a session practises judging, not coding, and the B-fix is a refactor of code you already wrote. Both parts end with every test green, so two sittings are fine.

---

## C-explore — The live home page, as Maya sees it (20 min, time-boxed)
**Level:** 2 (guided) · **New concepts:** the Supermodel tour; varying the environment (a dependency that is slow, not ready or down).
**Charter:** Explore the Watchful home page with `ingest-api` ready, slow, stalled, not ready and stopped (the Supermodel tour) to discover *your refinement: one question Maya would ask*.
**Tour:** **Supermodel** (EST ch. 4, the tourist district): only the surface, what Maya sees and reads. It fits because this week's changes are all on the surface: Day 007 made the page show the real state behind a placeholder, and Day 008 fixed its default address. Nobody has looked at the result as a user yet.
**Persona:** **Maya**, at home in the evening, opening the dashboard to check that everything is running (journey **J1**).
**Feature:** **F2** "Live detections and service status on the dashboard" (wave 1), journey step *J1: Maya opens the dashboard and checks that everything is running*.
**Serves:** goals 2 (QA/SDET: exploratory testing as a discipline), 4 (testing at every layer: the bugs become `@regression` scenario candidates for next week's Playwright work) and 7 (accessibility, if you try the keyboard or a screen reader).
**Setup (≈3 min), session (≈12 min), debrief (≈5 min):** [guide-c.md](guide-c.md). Two terminals, one command each: `challenges/day-009/stack.sh` starts the dashboard and `ingest-api`, and changes how `ingest-api` answers, with no code to write.

**Industry standard:**
- [Session-based testing (Jonathan and James Bach, 2000)](https://en.wikipedia.org/wiki/Session-based_testing): a charter, an uninterrupted time box, a session report and a debrief; PROOF = Past, Results, Obstacles, Outlook, Feelings.
- [Xray: exploratory testing tours](https://www.getxray.app/blog/test-tours-exploratory-testing-strategy-qa-teams/): Whittaker's districts, with the Supermodel tour (looks, not functions) in the tourist district and the Saboteur tour (take away what the software needs) in the seedy district.
- [W3C: Understanding SC 4.1.3 Status Messages](https://www.w3.org/WAI/WCAG21/Understanding/status-messages): a status that changes without taking focus must still reach screen reader users. Your status is an `<output>`, which is meant for exactly this.

**Compared with:** a scripted manual test case ("open the page, expect Healthy"). It checks what someone already thought of; a session finds what nobody did. Industry uses both: exploration to discover, automated regression scenarios to keep what was discovered. That's why every bug today becomes a scenario name.
**Book reference:** EST, ch. 4, "Exploratory Testing in the Large", the tourist district and its Supermodel tour; with DOET (revised ed.), ch. 4, "Knowing What to Do: Constraints, Discoverability, and Feedback", the section on feedback: does the page tell Maya what is happening, soon enough, in words she understands?

### Concepts practised
#### Judge the surface (industry term: **Supermodel tour**) · new
- **In simple words:** look only at what the user sees: the words, what appears and when, what changes. Ignore how it works underneath.
- **Why it matters here:** the code can be right and the page can still mislead Maya: a word she reads differently, or a state that looks the same as another.
- **Words you'll hear:** *tourist metaphor*, *tours* (Whittaker), *look and feel*, *UI review*, *heuristic evaluation* (Nielsen; Norman's principles are a set of heuristics).
- **Learn more:** [Xray: exploratory testing tours](https://www.getxray.app/blog/test-tours-exploratory-testing-strategy-qa-teams/) · [Software Testing Help: exploratory testing tours](https://www.softwaretestinghelp.com/exploratory-testing-tours/)

#### Change what the software depends on (industry terms: **environment variation**, **dependency failure**, **fault injection**) · new
- **In simple words:** keep the page the same and change the world around it: the service it asks is slow, says "not ready", or is gone.
- **Why it matters here:** in production, dependencies fail all the time. A status page that's only been seen with everything healthy hasn't really been tested.
- **Words you'll hear:** *Saboteur tour* (Whittaker), *chaos engineering*, *Toxiproxy* (a proxy that adds delay or cuts connections; Phase 5), *graceful degradation*.
- **Parallel:** Day 005's B tests did this with fakes (`TypeError("fetch failed")`, a timeout). Today you do it by hand, on the real stack, and look at the result as a user.
- **Learn more:** [Toxiproxy (Shopify)](https://github.com/Shopify/toxiproxy) · [Principles of Chaos Engineering](https://principlesofchaos.org/)

#### Review: charter, time box, PROOF debrief (Day 004); the `<Suspense>` placeholder and `connection()` (Day 007), from the outside this time

**Done when:**
```bash
bash challenges/day-009/check.sh session    # only "ok": no TODO, ≥ 5 notes, a real PROOF debrief
```
…and each bug has a GitHub issue, and a scenario name in the Bugs table (or a note on why not).

---

## B-fix — One address setting, and a README that tells the truth (≈8 min)
**Level:** 1. **New concepts:** none (a refactor: the code changes, the behaviour and the tests don't). **Feature:** F2 (wave 1), J1. **Serves:** goals 1 and 3 (spec, code and docs say the same thing). **Book reference:** NodeDP (4th ed.), ch. 10, "Testing: Patterns and Best Practices": unit tests are what make a refactor safe.

**Why** (from the Day 008 review, issues 1 and 2): `web/dashboard/lib/service-address.ts` still reads `process.env.LOCAL_INGEST_API`, a **second**, undocumented setting for the same address. The spec (`openspec/specs/dashboard-status/spec.md`, "The address of ingest-api is configuration") names one setting only: `INGEST_API_URL`. And `web/dashboard/README.md` says that with the default address the service "will show as Unavailable", which isn't true when `ingest-api` runs on that address (it's where `stack.sh api` starts it).

### Steps
1. **Refactor (3 min).** In `web/dashboard/lib/service-address.ts`, make `LOCAL_INGEST_API` the spec's address as plain text, reading no environment variable. Your tests from Day 008 already pin the address, so they're the safety net.
   **Check:** `lab test b` → **28 passed** (the same as before: a refactor keeps them green). `lab check b` → clean.
2. **Docs (3 min).** In `web/dashboard/README.md`, rewrite the sentence after "falls back to": say where a local `ingest-api` runs, and when (only when) the page shows "Unavailable".
   **Check:** `bash challenges/day-009/check.sh b-fix` → 2 × ok.
3. **Commit (1 min):** `lab save "one setting for ingest-api's address; README: when Unavailable shows"`

<details><summary>Hint: how do I know the refactor didn't change behaviour?</summary>The test "with no configured address, the local one is used" expects <code>http://localhost:8000</code>, written out. If you typed the address wrong, it goes red. Try it: change one character, watch it fail, change it back.</details>

**Done when:** `lab test b` → 28 passed, `lab check b` clean, `bash challenges/day-009/check.sh b-fix` → 2 × ok.

---

## Reading this week (optional, about 2 × 25 min, outside the 30 min)
Next week brings the first Playwright e2e scenario (from today's bugs) and the `CameraHeartbeat` event. Read just in time:
1. **NodeDP (4th ed.), ch. 10, "Testing: Patterns and Best Practices"**, the end-to-end testing part (≈25 min): what an e2e test should and shouldn't cover, and why there are few of them.
2. **DDIA (2nd ed.), ch. 5, "Encoding and Evolution"**, the opening sections on formats and backward and forward compatibility (≈25 min): `CameraHeartbeat` v1 is a promise to every camera; what may change later without breaking them?

**Reflection prompt:** pick one bug from today's session. Would a unit test have caught it, an e2e test, or only a person looking? Write 3–5 lines in your own words in `docs/reading-notes/` (never copy the book's text).

## Interview drill (optional, ≈5 min, outside the 30 min) · ML/AI system design
> **Design camera-health monitoring for Watchful: how do you notice a camera that is quietly failing (online, sending heartbeats, but its detections stopped making sense) before Maya does?**

Use the MLSDI steps: clarify requirements (which failures, how fast, false alarms Maya tolerates), frame it as an ML task (anomaly detection on each camera's own history, not a fixed rule), data and features (heartbeat gaps, detection rate per hour against the same hour last week, confidence drift, frame brightness), model (a baseline rule and a simple statistical model first), evaluation (offline: labelled past incidents; online: alerts Maya confirms), serving and monitoring. Connect it to today: "the service says ready" isn't "the service is working". Write your answer in `docs/interview/README.md` under "Practice answers".

**Coming next:** the first Playwright + playwright-bdd scenario on the home page (C, in 30-minute parts), probably from one of today's bugs; then `CameraHeartbeat` v1 (A); the first CircleCI pipeline needs a free CircleCI account (sign in with GitHub) when you have 5 minutes.

## After merging
Nothing to archive: today has no OpenSpec change. A session's findings become specs next week.

**When you stop for the day:** `lab feedback` (2 min). Tell it how long the warm-up took, too.
