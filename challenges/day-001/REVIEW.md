# Day 001 review

Reviewed on 2026-11-29 from PR #13 (squash-merged as `31664ef`) and its 31 commits. The mentor's sandbox couldn't reach PyPI or npm this run, so the **Python and TypeScript tests were reviewed by reading them, not run**. Run `lab test a` and `lab test b` to confirm that they're green on your machine. The repository settings were checked live through the GitHub REST API.

| Challenge | Status | In one line |
|---|---|---|
| A: health probes | **done, with one must-fix** | readiness is solid and concurrent with a timeout, but `/livez` runs the dependency checks, which the spec forbids. It's today's drill A. |
| B: `ServiceStatus` | **partial** | the component and its 3 tests are done (the red commit is first-class), but the page and the README still show the Next.js template. It carries over into today's B. |
| C: protect `main` | **done** | every baseline check passes. The ruleset is kept as code, and `SECURITY.md` and the PR template are well written. |

You did all three in one weekend, mostly without opening answer sheets (none were opened). That's a strong first day.

---

## A: health probes

### What went well
- **Readiness really is concurrent and bounded.** `app.py:37-39` wraps `asyncio.gather` in `asyncio.timeout`, the two hardest ideas of the day, used correctly the first time.
- **The hung-check test is excellent.** `test_health.py:65-71` hangs on `asyncio.Event().wait()`, which is more honest than `sleep(10)` because it never ends by itself. Your docstring explains why. Lines 80-81 also put a **guard timeout around the test itself**, so a broken app can't freeze the suite. That's an SDET habit many teams lack.
- **Commit history shows the steps:** "liveness probe" → "run readiness checks concurrently" → "readiness probe times out hung checks" → "lint and type checks clean". Each green step is visible (in the PR; see C about squash).
- **ADR-0005** (`docs/adr/0005-monorepo-layout-and-tooling.md`) compares four real options, including the cost of each, and has honest consequences ("CI must account for those dependencies when selecting checks"). That's the right level for an ADR.
- The 503 body leaks no internal details (no dependency names or messages), which satisfies the security checklist.

### Issues
1. **Correctness (must-fix): liveness checks the dependencies.** `app.py:17-19` loops over `readiness_checks` inside `/livez`. If Kafka goes down, liveness would hang or report a problem, and Kubernetes would restart every healthy pod: the **restart storm** the spec exists to prevent. The test passes only because the route still answers 200, with `{"ready": false}` in the body. This is a classic case of **a test that passes for the wrong reason**: it checks the status code, but not that the checks are never called. Today's drill A turns it into a regression test first (red), then the fix.
2. **HTTP semantics:** the 200 answer uses `application/problem+json` (lines 42-49). Problem details are for errors only, so a success should be plain `application/json`. The 503 is titled "Gateway Timeout" (line 32), which is 504's name. The `title` should match the status: "Service Unavailable". It's also used for a failed check, not only a timeout.
3. **The spec and the code disagree.** Your hang scenario says "does not responds `504` within 30 seconds", the test comment (line 78) says "the spec's 25-second limit", and the code uses `0.8` s while the test asserts `<= 1` s. Pick **one** number and write it in all three places. Drill A asks you to align them.
4. **Magic number:** `0.8` in line 38. Make it a named constant, or better, a `create_app` parameter with a default, so tests can pass a shorter budget.
5. **Stale comments:** "Stop at the first failed check" (lines 16 and 36) describes the old loop, not `gather`. A wrong comment is worse than no comment.
6. **A crashing check gives a 500.** If a check raises, `gather` re-raises it, and the probe returns a 500 instead of a clean 503. Kubernetes treats both as failing, but the response breaks the contract. See the alternative below.
7. **Small:** the root `pyproject.toml` says `requires-python = ">=3.12"`, but `.python-version` and the service say 3.15. Align it to `>=3.15`.

### Reference: an idiomatic alternative with `TaskGroup`
Your solution is correct apart from liveness. This version teaches two things: **structured concurrency**, and treating a crash as "not ready". The full answer sheet is `lab answer a 001`.
```python
ReadinessCheck = Callable[[], Coroutine[Any, Any, bool]]

async def all_ready(checks: Sequence[ReadinessCheck], budget: float) -> bool:
    try:
        async with asyncio.timeout(budget):            # 1. one time budget for everything
            async with asyncio.TaskGroup() as group:   # 2. start every check at once
                tasks = [group.create_task(check()) for check in checks]
    except (TimeoutError, ExceptionGroup):              # 3. too slow, or a check crashed
        return False
    return all(task.result() for task in tasks)         # 4. every check answered True
```
1. The `timeout` cancels the whole group when time runs out, and raises `TimeoutError`.
2. `TaskGroup` (Python 3.11+) owns its tasks. If one crashes, it cancels the others and raises an `ExceptionGroup`. No task is left running in the background. That's what **structured concurrency** means.
3. Both ways of failing mean "not ready", which gives a clean 503 and never a 500.
4. `task.result()` is safe here: the `async with` block only ends when every task has finished.

`gather(..., return_exceptions=True)` is the other good option (it's in the answer sheet). `TaskGroup` is what the Python docs now recommend for new code.

---

## B: `ServiceStatus`

### What went well
- **A real red commit:** `day-001: failing tests for service status` contains only tests. It's the cleanest TDD signal in the PR.
- **`<output>` instead of `<p role="status">`** (`components/service-status.tsx:6`). The HTML `<output>` element *already has* the `status` role, so you got the accessibility for free, with no ARIA attribute to forget. The general rule is to **use native HTML first, and ARIA only when there's no native element**. That's an idiomatic choice, better than the hint.
- **The drill paid off:** the `Record<ServiceState, string>` in `lib/service-state.ts` makes a missing label a compile error.
- Swapping in Oxlint and Oxfmt with the setup script, and keeping `vitest.config.mts` commented, is clean.

### Issues
1. **Not finished: the page.** `app/page.tsx` is still the create-next-app template. The commit "dashboard shows ingest-api status" changed only the test file. `web/dashboard/README.md` is also the template. → **Carried over** into today's B.
2. **The spec's "unknown" scenario means the wrong thing.** "Unknown when it is *unresponsive*" describes a service that doesn't answer, which is **unavailable**. Unknown means "we haven't heard yet", before the first result. The spec says the text "unknown", but the code and test say "Unknown": scenarios should quote the exact words. Fixed in today's B, step 1.
3. **The drill test misses a state:** `lib/service-state.test.ts:33` lists only `ready` and `unavailable`, so "every state has words" doesn't check `unknown`. Today's drill B fixes it.
4. **Commit messages:** 6 of your commits have no `day-001:` prefix ("added doc", ".", "openspec"…). `lab save "…"` adds the prefix for you. The review and the pace report use it.

### UX checklist (Norman, `docs/ux/PRINCIPLES.md`)
- **Feedback and conceptual model:** the state is in words, and colour isn't used yet: ✓ (WCAG 1.4.1).
- **Discoverability:** the component isn't on a page yet, so nobody can see it. That's today's B.
- "Unknown" is a mapping question: today you choose words that tell Maya *what's happening* ("Checking…" reads as feedback in progress; "Unknown" reads as an error). Your call, but write the exact words in the spec.

Reference for the carried-over part: `lab answer b 001`. It's best read *after* today's B.

---

## C: protect `main`

### What went well
- **Checked live:** ruleset `main protection ruleset` (id 28356351) is active on the default branch, with `pull_request` (0 approvals, conversations resolved), `non_fast_forward`, `deletion` and `required_linear_history`. Merge commits are off, rebase is on, and branches are deleted after merge. Private vulnerability reporting, secret scanning and push protection are all enabled. **Every check passes.**
- **Policy as code:** `.github/rulesets/protect-main.json` is the exact body you applied, so the rules are reviewable in git.
- **`SECURITY.md`** is better than most: private reporting steps, what to include, "don't include real secrets, personal data or footage of identifiable people" (it ties to ADR-0007), and honest expectations with no bounty.
- **The PR template** covers every confirmation in your spec, including privacy.
- Keeping the converted book HTML out of git (`.gitignore`) was the right call for copyright. No book text is in the history.

### Issues
1. **Squash is still allowed, and PR #13 was squash-merged.** That turned your 31 commits into one on `main`, which is exactly what the "linear history that keeps TDD commits" requirement is meant to prevent. Your red → green steps now exist only inside the PR. The ruleset's `allowed_merge_methods` is `["merge", "squash", "rebase"]`. → Today's C: **rebase only**, as code.
2. Small: `scripts/check-repo-baseline.sh` gets the repo name through `gh repo view` (GraphQL). That works on your machine; the mentor added a REST fallback so the check also runs in CI and in agent sessions.

---

## Industry insight
**"Green tests that don't test the requirement"** is the most common gap a consultant finds in a new client's suite. The liveness test checked the *symptom* (a 200) and not the *rule* (never call dependencies). In a client conversation, this is how you explain **mutation testing** (mutmut for Python, Stryker for TypeScript): a tool changes the code, for example adding a dependency call to `/livez`, and if no test fails, the test is too weak. Teams at Google and elsewhere use mutation scores in code review to spot this. The cheap version, for today, is to ask of every test: *"which wrong implementation would still pass this?"*

## Pace
Sources: `FEEDBACK.md` (A only: "done, at least 2.5 h"), `sessions.log` (the timer, 45 min, from the B sessions), and `python3 scripts/pace_report.py --pr 13 --day day-001`.

| Challenge | Estimate (with guide) | Reported | Measured from commits | Pace factor used |
|---|---|---|---|---|
| A | 50 min | ≥ 150 min | 59 min | **3.0** |
| B | 45 min | not reported | 36 min (timer 45 min) | **1.0** (timer) |
| C | 35 min | not reported | 74 min | **2.1** |

- **Average pace factor: 2.0.** Today is planned at that pace. The estimates in Day 002 are already multiplied by it.
- **TDD signals:** 1 test-only (red) commit, and 8 code commits without test changes (most are config and dev-container fixes, which is expected on day 1).
- **Friction:** 9 edits to challenge files (instruction fixes and the merge), 6 messages without the prefix, and several dev-container fixes. `lab start` was used for B (the timer worked).
- **Instruction errors fixed:** `guide-a` used `pytest -k livez`, which matches no test. You fixed it to `-k liveness`, and from now on the mentor runs every filter against the real test names before publishing.
- Please fill in B and C in `FEEDBACK.md` next time, even roughly ("30–60 min"). Two lines are enough, and they size tomorrow better than the commits do.

## Learning progress
- **Applied without help:** `asyncio.timeout`, `asyncio.gather`, the app factory with injected checks, union types plus `Record`, accessible queries by role, and rulesets as JSON. Native `<output>` shows you went beyond the guide.
- **Needs more practice:** what a test proves (liveness), HTTP semantics (problem details only for errors, status titles), and keeping the spec, test and code saying the same number.
- **Levels:** A stays at **1** (one must-fix), B stays at **1** (partial), and C stays at **2** (one done challenge; it moves up after two in a row). The concept ladder in `docs/learning/README.md` is updated.

## Interview drill
There's no answer in `docs/interview/README.md` yet. The Day 001 question is still open, and today's evidence (the liveness bug) makes a great STAR story for "a defect a test missed".
