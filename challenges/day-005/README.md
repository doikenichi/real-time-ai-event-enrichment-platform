# Day 005 — The dashboard asks for the truth, and your first exploratory session

Phase 0 · Foundations (`dashboard`: real readiness from `ingest-api`; the exploratory session carried over from Day 004) · total time ≈ 58 min **at your pace** (planned with your pace factor of 6.2, the average of your last three days)

> **Start here.** Day 004's review is in [`../day-004/REVIEW.md`](../day-004/REVIEW.md) (5 min to read). Drill A and challenge A are done, in one 47-minute run of commits. Two things came back: the exploratory session and the README C-fix were not started, so they're first on today's list, before the new work.
>
> **Loop:** do the warm-up first, **then** `lab start 005` (the timer shouldn't include the warm-up) → C-fix (3 min) → C-explore (18 min) → drill B → `bash challenges/day-005/setup.sh` → challenge B → `lab save "…"` at every red and green → `lab finish`. When you stop, run **`lab feedback`** (2 min; rough times are fine). The timer and feedback were empty on Day 004, so the review could only use commit times.
>
> **Housekeeping (done for you):** your Windows dev container fix had committed 47 files with Windows line endings (CRLF), and the lab data merge then doubled two CSV files. `.gitattributes` now stores every text file with LF, and `lab data` reads a doubled table once. After `lab pull`, if `git status` shows files you didn't touch, run `git add --renormalize . && git status`; it should come back clean.

| | Challenge | Drill | Level | At your pace |
|---|---|---|---|---|
| C-fix | Carried over: "How changes land" in the root `README.md` | — | 3 | 3 min |
| C-explore | Carried over: exploratory session, `POST /events`, Antisocial tour | — | session sheet | 18 min (time-boxed) |
| B | The dashboard asks `ingest-api`'s `/readyz` for its real state | [drill-b](drill-b.md): what a `/readyz` answer means | 1 · [guide-b](guide-b.md) | 9 + 28 min |
| A, C | Next: the 202 answer's real `event_id` (A, after your session); the first CircleCI pipeline (C) | — | — | Day 006 |

---

## C-fix — "How changes land" (≈3 min, do it first)
**Level:** 3. Unchanged from [Day 004](../day-004/README.md) (section C-fix). Doing it first means it can't slip a third time.

**Done when:** `grep -c "### How changes land" README.md` → `1`, `grep -c "applied with" challenges/day-002/README.md` → `0`, and `lab save "README: how changes land"`.

---

## C-explore — Exploratory session: `POST /events` with hostile input (≈18 min, time-boxed)
Everything is as written in [Day 004's README](../day-004/README.md) (section C-explore): the charter, the **Antisocial** tour, the persona **Dev**, the setup command and the session sheet `docs/testing/exploratory/sessions/day-004.md` (keep that file name; change the date in its title to today's). It counts as **this week's** exploratory session.

Since Day 004, `ingest-api` also logs refused fields (your challenge A). So for each refusal, look at the `LOG` lines as well as the answer: is the log useful to Dev? Does it say anything it shouldn't?

**Feature:** F1 (wave 1), J2; checks F6's privacy promise. **Serves:** goals 4 (exploratory testing) and 2 (QA/SDET). **Book reference:** EST, ch. 3 "Exploratory Testing in the Small" and ch. 4 "Exploratory Testing in the Large" (the Antisocial tour).

**Done when:** the session sheet has at least 5 notes, the bug table (or "no bugs found", with why you're confident), and all five PROOF lines; `lab save "exploratory session: POST /events, Antisocial tour"`. After your debrief (not before): `lab answer c-explore 004`.

---

## B — Full stack: the dashboard asks `ingest-api` for its real readiness (≈37 min with drill B)
**Level:** 1 (guided) · **New concepts:** a test double passed in (dependency injection, `vi.fn`), and `async`/`await` with a time limit (`fetch` + `AbortSignal.timeout`). The drill has no new concepts.

**Goal:** a function `fetchServiceState(baseUrl, fetch)` that asks `<baseUrl>/readyz` and answers `ready`, `unavailable` or `unknown`, honestly, including when no answer comes back in time.
**Feature:** **F2** "Live detections and service status on the dashboard" (wave 1), journey step *J1: Maya's morning check at 07:30, on her phone*: before she trusts "no entry", she needs to know Watchful was really watching. A status that always says "Unknown" tells her nothing; one that says "Healthy" while `ingest-api` is down is a false reassurance.
**UX principle (DOET, `docs/ux/PRINCIPLES.md`):** **feedback** must be accurate and timely. "No answer" is shown as *Unavailable*, never as *Healthy*; an answer that isn't a readiness answer is *Unknown*, not a guess.
**Serves:** goals 1 (TypeScript, async-first, current Node.js APIs), 4 (unit tests with test doubles, the base for the Playwright e2e later) and 2 (full stack: a UI that consumes a backend contract). Job: "front-end and back-end integration, automated testing" (Foci full stack posting).
**Context:** builds on Day 001's `ServiceState` and `STATE_LABELS` (`web/dashboard/lib/service-state.ts`) and Day 001's `/readyz` in `ingest-api` (200, or 503 after at most 0.8 s). The spec is `openspec/changes/show-real-readiness/`. The next B step calls it from the home page, with the address from configuration, and adds the first Playwright e2e scenario.
**Industry standard:** `fetch` is built into Node.js (since 18, stable since 21; you run 26) and Next.js, so no HTTP library is needed. `AbortSignal.timeout(ms)` is the standard way to give a request a time limit: the request then rejects with a `TimeoutError` (MDN). Kubernetes uses the same split you built in `ingest-api`: liveness ("restart me?") versus readiness ("send me traffic?"), and a dashboard reads readiness. In Next.js 16, a `fetch` in a Server Component isn't cached by default, and `cache: "no-store"` makes "never reuse an answer" explicit. Passing collaborators in (rather than mocking modules) keeps tests simple; Vitest 5's `vi.fn` records the calls.
- [MDN: `AbortSignal.timeout()`](https://developer.mozilla.org/docs/Web/API/AbortSignal/timeout_static)
- [Vitest: mock functions](https://vitest.dev/guide/learn/mock-functions)
- [Next.js: `fetch`](https://nextjs.org/docs/app/api-reference/functions/fetch) · [Kubernetes: liveness, readiness and startup probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/)

**Book reference:** NodeDP (4th ed.), ch. 5, "Asynchronous Control Flow Patterns with Promises and Async/Await": promises, `async`/`await` and handling a rejection with `try`/`catch`. Drill B: DOET (revised ed.), ch. 1, "The Psychopathology of Everyday Things", on feedback: wrong or vague feedback is worse than none.

### Concepts practised
#### Hand the test a stand-in (industry terms: **dependency injection**, **test double**, **spy**, **`vi.fn`**)
- **In simple words:** the function receives the thing that talks to the network as a parameter; the test passes a fake that answers what the test needs, and remembers how it was called.
- **Why it matters here:** you can't make a real server time out on demand, and unit tests must not need a network.
- **Words you'll hear:** *mock*, *stub*, *fake*, *spy*, *seam*, *ports and adapters*, *hermetic tests*.
- **Python parallel:** Day 001's `create_app(readiness_checks=[...])`, with fake checks in the tests. Same idea, other language.
- **Learn more:** [Vitest: mock functions](https://vitest.dev/guide/learn/mock-functions) · [Martin Fowler: Mocks Aren't Stubs](https://martinfowler.com/articles/mocksArentStubs.html)
- **Status:** new in TypeScript (review of the idea from Python, Day 001)

#### Wait, but not forever (industry terms: **promise**, **`async`/`await`**, **timeout**, **`AbortSignal`**)
- **In simple words:** `await` waits for an answer that comes later; a timeout signal makes the request give up, and the error becomes a value with `try`/`catch`.
- **Why it matters here:** a dashboard that waits forever for a dead service looks frozen: the gulf of evaluation, in Norman's words.
- **Words you'll hear:** *cancellation*, *deadline*, *fail fast*, *timeout budget*, *graceful degradation*.
- **Python parallel:** `asyncio.timeout(0.8)` in your `/readyz`.
- **Learn more:** [MDN: `AbortSignal.timeout()`](https://developer.mozilla.org/docs/Web/API/AbortSignal/timeout_static) · [MDN: Using promises](https://developer.mozilla.org/docs/Web/JavaScript/Guide/Using_promises)
- **Status:** new in TypeScript (review of `async`/`await` from Python)

#### Review: union types and `Record` (Day 001), equivalence partitioning (Day 004), parametrized tests (`test.each` is Vitest's `parametrize`)
- **Status:** review. Drill B practises all three, plus the edges of a range (**boundary value analysis**).

**0. Drill B (≈9 min):** [drill-b.md](drill-b.md). It writes `stateFromReadyzStatus`, which the challenge calls.
**1. Spec (≈2 min):** add the scenario *"an ingest-api that can't be reached is shown as unavailable"* to `openspec/changes/show-real-readiness/specs/dashboard-status/spec.md`.
**2. Red (≈8 min):** `bash challenges/day-005/setup.sh` adds `web/dashboard/lib/fetch-service-state.test.ts` with three tests. Write the fourth, named after your scenario → `lab test b fetch-service-state`: **4 failed**, `fetchServiceState is not a function`.
**3. Green → refactor (≈12 min):** `READINESS_TIMEOUT_MS`, a `FetchReadyz` type and `fetchServiceState` in `web/dashboard/lib/readiness.ts`.
**4. Docs (≈6 min):** a "Service states" table in `web/dashboard/README.md` (it still mentions "degraded").

**Done when:**
```bash
lab test b                                     # all passed: drill B (7) + challenge B (4) + Day 001–002 tests
lab check b                                    # tsc and Oxlint clean
openspec validate show-real-readiness --strict
```
<details><summary>Hint: where does the status come from?</summary>The <code>Response</code> that <code>await fetchReadyz(...)</code> gives back has a <code>status</code> number. guide-b, step 3, has three more hints.</details>

---

## Stretch (optional)
- B: call it from the page. Make `Home` an `async` Server Component that awaits `fetchServiceState(process.env.INGEST_API_URL ?? "http://localhost:8000")` for `ingest-api`. (Day 002's page test will need `render(await Home())`.) Tomorrow's B step does this properly, test-first.
- A (from the review): a refused **confidence** also writes `detection_rejected` with `refused_fields: ["confidence"]`. Is that what the spec says? Decide, add a scenario either way, and the test that pins it.

## Interview drill (optional, ≈5 min, outside the 60 min) · QA/SDET angle
> **Your UI shows a service's health by calling its `/readyz`. How do you test the "service is down" and "service is slow" cases at each layer (unit, integration, e2e), without waiting for real timeouts in every test?**

Use today as evidence: the injected fake fetch (unit), why the time limit is longer than the service's own budget, and the scenario names you wrote. Then go wider: a real but stopped container with Testcontainers (integration), Toxiproxy adding latency between the two (resilience), Playwright's `page.route` to fake a slow API in the browser (e2e), and asserting what the user sees ("Unavailable"), not how the code got there. Write your answer in `docs/interview/README.md` under "Practice answers".

**Coming next:** Day 006: (A) the 202 answer returns the real `event_id` (your session will likely find why), (B) the home page shows the real state, and the first Playwright e2e scenario; then the first CircleCI pipeline (C).

## After merging
`openspec archive show-real-readiness -y` and `openspec archive log-rejected-fields-safely -y` (still open from Day 004). `openspec list` shows what's left.

**When you stop for the day:** `lab feedback` (2 min). Tell it how long the warm-up took, too.
