# Day 007 — The home page learns to ask

Phase 0 · Foundations (the dashboard shows `ingest-api`'s real state) · total time ≈ 30 min **at your pace**, your new daily target (planned with a coding pace factor of 12)

> **Start here.** Day 006's review is in [`../day-006/REVIEW.md`](../day-006/REVIEW.md) (5 min to read). Everything is done. The best moment: you spotted an assertion that could never run.
>
> **Loop:** warm-up first, **15 minutes at most**, **then** `lab start 007` → drill B → challenge B, steps 1 to 3 → `lab save "…"` at every red **and** green → `lab finish`. When you stop, run **`lab feedback`** (2 min). Day 006 has no timer and no feedback, so its pace is a guess.
>
> **Stuck for 10 minutes?** Open the next hint. **20 minutes?** Ask the AI tutor: *"explain step N of day-007 guide-b, don't give me the code"*.

| | Challenge | Drill | Level | At your pace |
|---|---|---|---|---|
| B, part 1 | A status that asks `ingest-api` before it shows anything | [drill-b](drill-b.md): which address to ask | 1 · [guide-b](guide-b.md), steps 1–3 | 12 + 18 min |
| B, part 2 | The home page shows it, behind a placeholder | — | 1 · guide-b, steps 4–5 | Day 008, 14 min |
| A-fix | The contract names the right schema for each answer | — | 2 (steps below) | Day 008, 3 min |

Two sittings are fine: the drill (12 min), then B (18 min). First, 10 seconds: close issue #28 with a link to PR #27.

---

## A-fix — The contract names the right schema (≈3 min, **Day 008**)
**Level:** 2. **Feature:** F1 (wave 1), J2. **Serves:** goals 3 (contracts first) and 4 (a test at the contract layer). **Book reference:** DDIA (2nd ed.), ch. 5, "Encoding and Evolution": a published schema is a promise to programs you can't see.

In `docs/contracts/openapi.yaml`, `/events`, the success schema sits under the error answer (the review's issue 1). My old check only asked whether the YAML parses, so it couldn't notice. This time a **contract test** reads the file and says what each answer must name.

1. **Red:** `bash challenges/day-007/setup.sh a-fix`, then `lab test a contract` → **2 failed**. The `202` case says `assert None == {…}` (no body described). The `422` case shows two schema names that differ. `lab save "failing contract tests: the schema of each POST /events answer"`.
2. **Green:** in the YAML, give `"202"` its `content`, and give `"422"` back its own schema. The test's table says which schema belongs where; `"422"` already has the shape to copy.

**Done when:**
```bash
lab test a contract      # 2 passed
lab save "contract: each POST /events answer names its own schema"
```
<details><summary>Hint: the 202 case still says <code>None</code></summary>Indentation: <code>content:</code> goes directly under <code>description:</code>, in the same column. And the media type of a success isn't <code>application/problem+json</code>.</details>

---

## B — Full stack: the home page shows the real state (today: part 1, ≈30 min with drill B)
**Level:** 1 (guided) · **New concepts:** configuration from the environment (the drill), and a component that waits behind a placeholder (the challenge). One per part.

**Goal (parts 1 and 2):** Maya opens the home page and reads "Healthy" or "Unavailable", according to what `ingest-api` really answers. Until the answer arrives, she reads "Unknown".
**Feature:** **F2** "Live detections and service status on the dashboard" (wave 1), journey step *J1: Maya opens the dashboard in the morning and checks that everything is running*.
**Serves:** goals 1 (TypeScript, async, React's current model) and 2. A [current Foci full stack posting](https://freehire.me/jobs/full-stack-developer-foci-solutions-3i224vt6) asks for "modern frontend frameworks like [React/Next.js/etc.]", "12-factor app principles" and "spec-driven development": today has all three.
**Context:** this connects pieces you already built: `fetchServiceState` (Day 005), `ServiceStatus` (Day 001) and the page (Day 002). The spec is `openspec/changes/show-real-state-on-home/`.
**Industry standard:** in the Next.js App Router, a page's data is fetched on the server, in an `async` component. With Cache Components on (`cacheComponents: true`, already in `web/dashboard/next.config.ts`), anything that must be fresh on each visit goes inside `<Suspense>`: the rest of the page is sent at once, and the fresh part follows in the same response. The build fails if you forget it.
- [Next.js: Caching, streaming uncached data](https://nextjs.org/docs/app/getting-started/caching)
- [React: `<Suspense>`](https://react.dev/reference/react/Suspense)
- [The Twelve-Factor App: Config](https://12factor.net/config)

**Compared with:** fetching in the browser with `useEffect`. That shows an empty page first, needs `ingest-api` reachable from Maya's browser, and needs CORS. Asking from the server keeps the address private.
**Book reference:** DOET (revised ed.), ch. 1, "The Psychopathology of Everyday Things": feedback must be immediate, and it must be true. Drill B: APP, Appendix B, "A Template Project Structure" (free at cosmicpython.com): configuration comes from environment variables, with defaults for local work. The book shows it in Python; the idea is the same here.
**UX principle:** **feedback**. The page never waits in silence, and "Unknown" is honest: we haven't heard back yet. The words come from the same map as before, so the **conceptual model** doesn't change.

### Concepts practised
#### Settings live outside the code (industry terms: **configuration from the environment**, **twelve-factor config**)
- **In simple words:** the address of `ingest-api` is different on your laptop and on a server. The code stays the same; each place sets its own value in an **environment variable**, a named text the operating system gives to a program.
- **Why it matters here:** the same dashboard build must work in the dev container, in CI and deployed.
- **Words you'll hear:** *env var*, *default* (the value used when nothing is set), *12-factor app* (a well-known list of rules for deployable services), *hard-coded* (the opposite).
- **Python parallel:** `os.environ.get("INGEST_API_URL")`.
- **Learn more:** [12factor.net: Config](https://12factor.net/config) · [Next.js: Environment variables](https://nextjs.org/docs/app/guides/environment-variables)
- **Status:** new

#### A part of the page that waits (industry terms: **async Server Component**, **Suspense boundary**, **streaming**)
- **In simple words:** one component is allowed to wait for an answer. You wrap it, and say what to show meanwhile. The rest of the page doesn't wait.
- **Why it matters here:** a slow `ingest-api` (up to 1 s) must not give Maya a blank page.
- **Words you'll hear:** *fallback* (what shows meanwhile), *static shell* (the part sent at once), *Server Component* (runs on the server, never in the browser), *skeleton*.
- **Python parallel:** `await` in a route: the function waits, the server doesn't.
- **Learn more:** [React: `<Suspense>`](https://react.dev/reference/react/Suspense) · [Next.js: Caching](https://nextjs.org/docs/app/getting-started/caching)
- **Status:** new (the async component today, the placeholder on Day 008)

#### Review: a fake passed in (`vi.fn`), `async`/`await`, components and props, `test.each`, both sides of a rule
- **Status:** review (Days 001, 002 and 005). The guide shows each one again, briefly.

**0. Drill B (≈12 min):** [drill-b.md](drill-b.md). It writes `serviceAddress`, which the challenge calls.
**1. Spec (≈1 min):** read the second requirement.
**2. Red (≈8 min):** `bash challenges/day-007/setup.sh b`, then the "can't be reached" test.
**3. Green (≈9 min):** `LiveServiceStatus`, an `async` component.
**4. Day 008, the page (≈10 min):** show it on the home page, behind its placeholder.
**5. Day 008, docs (≈4 min):** `web/dashboard/README.md`.

**Done when:**
```bash
lab test b                                  # 28 passed
lab check b                                 # clean
```
Day 008 adds the real page: `bash challenges/day-007/check-home.sh` → 2 × ok.

---

## Stretch (optional, after Day 008)
- Draw the visit as a sequence diagram (Mermaid) in `docs/architecture/README.md`, §6 "Runtime view": Maya's browser → dashboard → `ingest-api`, with the placeholder sent before the answer.
- Run both services yourself: `bash challenges/day-007/run-ingest-api.sh` in one terminal, `pnpm --dir web/dashboard dev` in another, open <http://localhost:3000>, then stop `ingest-api` and reload.

## Interview drill (optional, ≈5 min, outside the 30 min) · full stack
> **Your page needs data from a service that sometimes takes a second, and is sometimes down. What does the user see in each case, and where does the code decide it?**

Cover: what can be sent at once and what must wait; the placeholder and why it must be honest; the time limit and who sets it; "down" as a normal state rather than an error page; server-side or browser-side fetching; and how you test slow, down and healthy. Evidence: today's page, Day 005's time limit, and `check-home.sh`. Write your answer in `docs/interview/README.md` under "Practice answers".

**Coming next:** Day 008 (≈30 min): B part 2, the A-fix, and (A) the rejection log names only `extra_forbidden` fields. Then one at a time: an exploratory session on the live page, the first Playwright e2e scenario (C), and the first CircleCI pipeline (it needs a free CircleCI account).

## After merging
Nothing today. The OpenSpec change stays open until Day 008 finishes it.

**When you stop for the day:** `lab feedback` (2 min). Tell it how long the warm-up took, too.
