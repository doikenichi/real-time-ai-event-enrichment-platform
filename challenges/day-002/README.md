# Day 002 — The first camera event, the dashboard page, and rebase-only merges

Phase 0 · Foundations (event schema v1, dashboard, repo baseline) · total time ≈ 59 min **at your pace** (the estimates below already include yesterday's pace factor of 2.0)

> **Start here.** Yesterday's review is in [`../day-001/REVIEW.md`](../day-001/REVIEW.md) (5 min to read). Today has one fix and two carry-overs folded in, so there are still only 3 challenges. **Work in this order: A → B → C.** If you run out of time, stop after B; C carries over, and that's fine.
>
> **Loop:** merge this PR (**Rebase and merge**), then `lab start 002`, `bash challenges/day-002/setup.sh`, … `lab save "…"` at every red and green … `lab finish`. Fill in [`FEEDBACK.md`](FEEDBACK.md) for **all three** challenges at the end (2 min, rough times are fine).

| | Challenge | Drill | Level | At your pace |
|---|---|---|---|---|
| A | The `CameraDetection` event, privacy by design | [drill-a](drill-a.md): liveness bug → regression test | 1 · [guide-a](guide-a.md) | 8 + 22 min |
| B | The home page shows service status | [drill-b](drill-b.md): the monitored-services list | 1 · [guide-b](guide-b.md) | 5 + 12 min |
| C | Rebase merges only, as code | [drill-c](drill-c.md): the failing checks first | 2 · [guide-c](guide-c.md) | 4 + 8 min |

There's no exploratory session this week yet: the first one needs `POST /events` to explore (ROADMAP Phase 0). It's planned for later this week.

---

## A — Backend: the `CameraDetection` event (≈30 min with drill A)
**Level:** 1 (guided) · **New concepts:** Pydantic models with validation, and a test spy (drill)

**Goal:** the platform's first event type, `CameraDetection`, validated at the boundary, so that it can't carry identity attributes. Plus yesterday's liveness bug, fixed test-first.
**Feature:** **F1** "Simulated cameras send detections and heartbeats" (wave 1), the journey step *J2: the back-door camera sees a person at 02:14*. It also prepares **F6** (privacy guard, wave 2).
**Serves:** goals 1 (Python, latest Pydantic v2), 5 (privacy by design, ADR-0007), 3 and 4 (spec → test, a regression test from review). Job: "production-grade" APIs (Foci); and for QA/SDET roles, turning a found bug into a regression test.
**Context:** `ingest-api` has health probes (Day 001). Next, `POST /events` will accept this model. Today is only the model.
**Industry standard:** validate at the boundary with a schema, and **refuse unknown properties** rather than silently dropping them. Accepting fields a client shouldn't set is OWASP API3:2023, *Broken Object Property Level Authorization* (also called mass assignment). Pydantic's default is `extra="ignore"`. `extra="forbid"` makes a producer's mistake fail loudly in its contract tests, and the published JSON Schema then says `additionalProperties: false`. Pydantic 2.14 (October 2026) is the current release and supports Python 3.15.
- [Pydantic: configuration (`extra`, `frozen`)](https://docs.pydantic.dev/latest/api/config/) · [Pydantic v2.14 release notes](https://pydantic.dev/articles/pydantic-v2-14-release)
- [OWASP API Security Top 10 (2023): API3, Broken Object Property Level Authorization](https://owasp.org/API-Security/editions/2023/en/0xa3-broken-object-property-level-authorization/)
- [JSON Schema: `additionalProperties`](https://json-schema.org/understanding-json-schema/reference/object#additionalproperties)

**Book reference:** FP (2nd ed.), ch. 5, "Data Class Builders": Python has several ways to build classes that mainly hold data (named tuples, dataclasses), and Pydantic is one more, which also *validates*. Also DDIA (2nd ed.), ch. 5, "Encoding and Evolution": a schema is a contract between producers and consumers, so decide early how strict it is.

### Concepts practised
#### The guard at the door (industry terms: **schema validation**, **data model**, **Pydantic**)
- **In simple words:** a class that checks incoming data against rules (types, ranges, allowed words) and refuses anything that doesn't fit.
- **Why it matters here:** every camera event enters through this model, so bad or unsafe data stops at the door.
- **Words you'll hear:** *parse, don't validate*, *constraint*, *JSON Schema*, *contract*.
- **Learn more:** [Pydantic: models](https://docs.pydantic.dev/latest/concepts/models/) · [fields and constraints](https://docs.pydantic.dev/latest/concepts/fields/)
- **Status:** new

#### A fake that takes notes (industry terms: **test spy**, **regression test**)
- **In simple words:** a fake that records how it was called, so a test can prove something did *not* happen.
- **Why it matters here:** it catches yesterday's liveness bug, which a status-code-only test missed.
- **Words you'll hear:** *test double*, *mock*, *stub*, *mutation testing*.
- **Learn more:** [Martin Fowler: test double](https://martinfowler.com/bliki/TestDouble.html)
- **Status:** new

#### Review: red → green, fakes, ruff and mypy
- **Status:** review (Day 001)

**1. Spec (≈3 min):** read `openspec/changes/add-camera-detection-event/`, and add the scenario *"a timestamp without a time zone is rejected"*.
**2. Red:** copy `challenges/day-002/starter/services/ingest-api/tests/test_events.py` into `services/ingest-api/tests/`, then write your scenario's test.
**3. Green → refactor:** `ingest_api/events.py`, `CameraDetection(BaseModel)`, with field constraints, a `Literal` label, a time-zone-aware timestamp and `ConfigDict(extra="forbid", frozen=True)`.
**4. Docs (≈2 min):** `docs/contracts/schemas/camera-detection.v1.json`, generated from the model (guide-a, step 7).

**Done when:**
```bash
lab test a              # 12 passed (5 health + 7 events)
lab check a             # ruff and mypy --strict clean
openspec validate add-camera-detection-event --strict
```
<details><summary>Hint: which datetime type?</summary>Pydantic has a datetime type that requires a time zone. guide-a, step 6, has two more hints.</details>

---

## B — Full stack: the home page shows service status (≈17 min with drill B)
**Level:** 1 (guided) · **New concepts:** a typed array of objects (drill), and rendering a list with `key`

**Goal:** Maya opens Watchful and sees a "Watchful" heading and the state of `ingest-api` in words, instead of the Next.js template.
**Feature:** **F2** "Live detections and service status on the dashboard" (wave 1), the journey step *J1: Maya opens the app*.
**Serves:** goals 1 (TypeScript, React), 4 (component and page tests), 7 (accessibility). Job: full stack front end (React and Next.js).
**Context:** carried over from Day 001 B: the component exists but isn't on a page yet. Tomorrow it gets real data.
**Industry standard:** Next.js documents Vitest with React Testing Library for synchronous Server and Client Components (async Server Components need E2E tests instead), and its example test renders `app/page.tsx` directly. React needs a stable, unique `key` per list item.
- [Next.js: setting up Vitest](https://nextjs.org/docs/app/guides/testing/vitest)
- [React: rendering lists and keys](https://react.dev/learn/rendering-lists)
- [WCAG 2.2: Use of Color (1.4.1)](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html)

**Book reference:** DOET (revised), ch. 1, "The Psychopathology of Everyday Things": good design gives **feedback** and supports the user's **conceptual model**. "Unknown" is feedback that tells Maya the system is checking, not broken.
**UX principle:** feedback and conceptual model (see guide-b, the end).

### Concepts practised
#### A list of things with the same shape (industry terms: **typed arrays**, **object types**)
- **In simple words:** a list where every item must have the same fields, checked by TypeScript.
- **Why it matters here:** the dashboard will watch more services soon, and adding one is one line, checked by the compiler.
- **Words you'll hear:** `readonly`, *type alias*, *structural typing*.
- **Learn more:** [TypeScript: object types](https://www.typescriptlang.org/docs/handbook/2/objects.html)
- **Status:** new
#### One component per item (industry terms: **list rendering**, **keys**, **Server Components**)
- **In simple words:** `map` turns each item into a piece of the page, and `key` tells React which piece is which.
- **Why it matters here:** the incident list and the camera list will work the same way.
- **Words you'll hear:** *reconciliation*, *App Router*, *server vs client component*.
- **Learn more:** [React: rendering lists](https://react.dev/learn/rendering-lists)
- **Status:** new
#### Review: union types and `Record`, accessible queries by role
- **Status:** review (Day 001)

**1. Spec (≈3 min):** fix the Day 001 "unknown" scenario (before the first result, the exact words) and archive that change. Then add *"the home page shows one status per monitored service"* to `openspec/changes/show-service-status-on-home/`.
**2. Red:** `bash challenges/day-002/setup.sh`, then `lab test b page`.
**3. Green → refactor:** replace `app/page.tsx`: an `<h1>Watchful</h1>`, and `MONITORED_SERVICES.map(...)` → `ServiceStatus` with `key`.
**4. Docs (≈1 min):** `web/dashboard/README.md`: run, test, and what the page shows.

**Done when:**
```bash
lab test b              # all pass, including services.test.ts and page.test.tsx
lab check b             # tsc and oxlint clean
openspec validate show-service-status-on-home --strict
```

---

## C — DevOps and security: rebase merges only, as code (≈12 min with drill C)
**Level:** 2 (supported) · **New concepts:** reading API JSON with `jq` (drill), and applying configuration with `PUT` (idempotent)

**Goal:** `main` accepts only **Rebase and merge**, enforced by both the repository setting and the ruleset, with the ruleset file in git as the source of truth.
**Feature:** a delivery enabler for wave 1 (persona Dev). Every F1–F3 change lands through this gate with its TDD history intact.
**Serves:** goals 5 (secure by default), 10 (a robust, measurable build system: DORA's metrics and `git bisect` need small, intact commits), and 3 (TDD evidence). Job: DevOps practices, and quality gates for QA/SDET.
**Context:** Day 001's baseline passes, but squash was still allowed, and PR #13 was squashed into one commit (see the review).
**Industry standard:** GitHub rulesets can restrict the merge methods for a branch (`allowed_merge_methods` on the `pull_request` rule), and `PUT /repos/{owner}/{repo}/rulesets/{id}` replaces a ruleset from a file, the same declarative, idempotent apply that Terraform and GitOps use. Branch protection is an OpenSSF Scorecard check.
- [GitHub REST: repository rulesets (create, update)](https://docs.github.com/en/rest/repos/rules)
- [GitHub: about merge methods](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/about-merge-methods-on-github)
- [OpenSSF Scorecard: Branch-Protection](https://github.com/ossf/scorecard/blob/main/docs/checks.md#branch-protection)

**Book reference:** DDIA (2nd ed.), ch. 2, on maintainability: *operability* and *evolvability* mean making the system easy to run and to change. A history of small, intact commits is what makes a past change understandable, and reversible, months later.

### Concepts practised
#### Ask the API, read the answer (industry terms: **REST API**, **JSON**, **`jq`**)
- **In simple words:** `gh api` asks GitHub for data as JSON, and `jq` picks out the one value you need.
- **Why it matters here:** every baseline check is an API question with a true or false answer.
- **Words you'll hear:** *endpoint*, *filter*, *policy check*, *drift detection*.
- **Learn more:** [jq manual](https://jqlang.org/manual/)
- **Status:** new
#### Make it exactly this (industry terms: **declarative configuration**, **idempotent `PUT`**)
- **In simple words:** send the whole desired state, and the server makes it so. Doing it twice changes nothing.
- **Why it matters here:** the JSON file in git stays the truth, and Terraform and Argo CD work the same way later.
- **Words you'll hear:** *configuration drift*, *desired state*, *GitOps*.
- **Learn more:** [MDN: idempotent](https://developer.mozilla.org/en-US/docs/Glossary/Idempotent)
- **Status:** new

**1. Spec (≈2 min):** add the "ruleset in git matches GitHub" scenario to `openspec/changes/require-rebase-merges/`.
**2. Red:** drill C, two failing checks.
**3. Green:** add `allowed_merge_methods` to the ruleset file, then `PUT` it; turn off squash with `PATCH`.
**4. Docs (≈2 min):** `README.md`, Security: how changes land, and why.
Changes land on `main` only through PRs merged with **Rebase and merge**. This keeps every red → green commit in the history, so code review and `git bisect` can see each step. The rules live in `.github/rulesets/protect-main.json` and are applied with `gh api --method PUT`.

**Done when:**
```bash
scripts/check-repo-baseline.sh      # All checks passed. (14 checks)
bash challenges/day-001/check-drill-c.sh
openspec validate require-rebase-merges --strict
```

---

## Stretch (optional)
- A: would you add a `vehicle_colour` field to `CameraDetection`? Is a colour identity data? Write 2–3 lines in `docs/reading-notes/` or as an ADR-0007 note. (Hint: alone it isn't; combined with a time and a place, it can single someone out.)
- B: give `ServiceStatus` a `data-state` attribute, and style "unavailable" with a border *in addition to* the words.
- C: add `.github/ISSUE_TEMPLATE/` with bug, feature and security-hardening templates (ROADMAP, Phase 0).

## Interview drill (optional, ≈5 min, outside the 60 min) · full stack angle
> **A producer sends your API a camera event with a field your schema doesn't define, such as `face_embedding`. Should the API reject it, ignore it, or strip it? How do you decide, and how do you test it?**

Use today as evidence: `extra="forbid"` and its `extra_forbidden` test, the published JSON Schema (`additionalProperties: false`), the trade-off with the *tolerant reader* pattern (ignoring unknown fields helps schema evolution), and where stripping fits (an adapter for third-party payloads such as Frigate, F6). Write your answer in `docs/interview/README.md` under "Practice answers". It gets reviewed tomorrow.

**Coming next (Day 003, A):** your answer is in `docs/interview/README.md` with feedback, and it becomes a challenge: `POST /events` refuses unknown fields and logs their **names, never their values** (`openspec/changes/log-rejected-fields-safely/`).

## After merging
`openspec archive add-camera-detection-event -y`, `openspec archive show-service-status-on-home -y` and `openspec archive require-rebase-merges -y` (and `add-repository-security-baseline`, if you haven't yet).
