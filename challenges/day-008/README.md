# Day 008 — Tests that can fail

Phase 0 · Foundations (`ingest-api` and the dashboard tell the truth) · total time ≈ 28 min **at your pace** (planned with a pace factor of 16)

> **Start here.** Day 007's review is in [`../day-007/REVIEW.md`](../day-007/REVIEW.md) (5 min to read). Everything is done, plus Day 008's part. The best moment: you found that the page was frozen at build time, and fixed it with `connection()`. Yesterday's 120 minutes were mostly my instructions' fault; today is three small pieces.
>
> **Loop:** warm-up first, **15 minutes at most**, **then** `lab start 008` → B-fix → drill A → challenge A → `lab save "…"` at every red **and** green → `lab finish`. When you stop, run **`lab feedback`** (2 min).
>
> **Stuck for 10 minutes?** Open the next hint. **15 minutes?** Stop, write `feedback: step N` on the PR, and I'll split it. Or ask the AI tutor: *"explain step N of day-008 guide-a, don't give me the code"*.

| | Challenge | Drill | Level | At your pace |
|---|---|---|---|---|
| B-fix | The address test names the spec's value | — | 1 (steps below) | 8 min |
| A | The rejection log names only unknown fields | [drill-a](drill-a.md): `refused_field_names` | 2 · [guide-a](guide-a.md) | 8 + 12 min |

Three sittings are fine: each piece ends with every test green.

**Today's one idea, in both languages:** a test is only worth something if it **can fail**. The B-fix finds one that can't (TypeScript); drill A and challenge A write ones that can (Python).

---

## B-fix — The address test names the spec's value (≈8 min)
**Level:** 1. **Feature:** F2 (wave 1), J1: Maya opens the dashboard and checks that everything is running. **Serves:** goals 2 (QA/SDET: judging test quality) and 4. **Book reference:** NodeDP (4th ed.), ch. 10, "Testing: Patterns and Best Practices", the section on writing unit tests: what a unit test should assert.

### Concept card: a test that can't fail (industry terms: **tautological test**, **test oracle**) · new
- **In simple words:** a test compares what the code gives with what you *expect*. If the expected value comes from the code itself, the two always agree, and the test passes even when the code is wrong.
- **Where you met it:** `service-address.test.ts` checks `toBe(LOCAL_INGEST_API)`. `LOCAL_INGEST_API` holds `""`, the spec says `http://localhost:8000`, and the test is green.
- **Words you'll hear:** *test oracle* (where the expected value comes from: the spec, not the code), *test smell*, *vacuous test*, *mutation testing* (change the code on purpose; a good test notices), *Stryker* (TypeScript), *mutmut* (Python).
- **Python parallel:** `assert total(cart) == total(cart)`.
- **Learn more:** [Vitest: expect](https://vitest.dev/api/expect) · [Stryker: introduction to mutation testing](https://stryker-mutator.io/blog/introduction-to-mutation-testing/) · [SpecStory: tautological tests](https://specstory.com/learning/test-quality/tautological-test)

**Example (a different problem):** a shop's tax test.
```ts
expect(taxFor(100)).toBe(100 * TAX_RATE);  // tautological: copies the code's formula
expect(taxFor(100)).toBe(5);               // the oracle is the spec: 5% of 100
```

### Steps
1. **Red (3 min).** In `web/dashboard/lib/service-address.test.ts`:
   - under the imports, add a constant `DEV_CONTAINER_ADDRESS` holding the address from the spec (`openspec/changes/show-real-state-on-home/specs/dashboard-status/spec.md`, first requirement), written out as text
   - in the three tests that use `LOCAL_INGEST_API`, expect `DEV_CONTAINER_ADDRESS` instead, and remove `LOCAL_INGEST_API` from the import
   - in `test.each`, use `"   "` (three spaces) and put `(%j)` in the test name, so the report shows which value it ran

   **Check:** `lab test b service-address` → **3 failed | 1 passed**, each with `expected '' to be 'http://localhost:8000'`. Red for the right reason: the test finally reads the spec.
   **Commit:** `lab save "failing tests: the local address is the spec's, not whatever the constant holds"`
2. **Green (2 min).** In `web/dashboard/lib/service-address.ts`, give `LOCAL_INGEST_API` the spec's address. It's a fixed default, so it reads no environment variable of its own.
   **Check:** `lab test b` → **28 passed**, `lab check b` → clean.
   **Commit:** `lab save "the local address is http://localhost:8000, as the spec says"`
3. **Docs (3 min).** In `web/dashboard/README.md`, the paragraph about `INGEST_API_URL` says it falls back to an empty address. Say what it falls back to now. Then, in `live-service-status.tsx`, keep `await connection()`, and make its comment say *why*: without it, a fetch that fails fast during the build can be frozen into the page. Tick the boxes in `openspec/changes/show-real-state-on-home/tasks.md`.
   **Commit:** `lab save "dashboard README: the local default; why connection() stays"`

<details><summary>Hint: TypeScript says <code>LOCAL_INGEST_API</code> is declared but never used</summary>You no longer import it in the test file. Remove it from the <code>import { … }</code> line.</details>

**Done when:** `lab test b` → 28 passed, `lab check b` clean. Optional (≈30 s): `bash challenges/day-007/check-home.sh` → 2 × ok.

---

## A — The rejection log names only unknown fields (drill 8 min + challenge 12 min)
**Level:** 2 (guided) · **New concepts:** a list comprehension with a filter (drill), and expected values written out, never computed (drill). The challenge itself is review.

**Goal:** the `detection_rejected` warning fires only when a camera sends a field the schema doesn't define, such as `face_embedding`. A confidence of `1.5` is refused with a `422`, but writes no such warning.
**Feature:** **F1** "Simulated cameras send detections and heartbeats into the platform" (wave 1), journey step *J2: a camera sends a detection, and ingest-api accepts or refuses it*; it prepares F6 (suppress false alarms): an alert that fires on typos teaches Dev to ignore it.
**Serves:** goals 1 (idiomatic Python), 4 (testing at every layer: a negative test) and 5 (privacy by design, ADR-0007).
**Context:** the Day 004 review found that the handler names the field of **every** error. The spec is `openspec/changes/log-only-unknown-fields/`. Today's tests are named after its scenarios.
**Industry standard:**
- [Pydantic: validation errors, `extra_forbidden`](https://pydantic.dev/docs/validation/latest/errors/validation_errors/): each error has a `type` (why) and a `loc` (where). Filter on the type, never on the message text, which can change between versions.
- [pytest: how to manage logging (`caplog`)](https://docs.pytest.org/en/stable/how-to/logging.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): log security events precisely, and never log personal data. A noisy security log is an ignored one.

**Compared with:** checking `error["msg"]` for "Extra inputs are not permitted". It works today and breaks on the next Pydantic wording change; `type` is the stable, documented key.
**Book reference:** FP (2nd ed.), ch. 2, "An Array of Sequences", the section on list comprehensions and generator expressions: why a listcomp with a filter is the idiomatic way to build a new list, and when it gets too long to read.

### Concepts practised
#### Keep only the items you want (industry terms: **list comprehension with a filter**, **filter predicate**) · new
- **In simple words:** `[x for x in items if test(x)]` builds a new list with only the items that pass the test. The original list is unchanged.
- **Why it matters here:** `exc.errors()` holds every error; the log needs only the `extra_forbidden` ones.
- **Words you'll hear:** *listcomp*, *predicate* (the yes/no test), *pure function* (same input, same output, no side effects), *generator expression* (the same with `(…)`, lazy).
- **TypeScript parallel:** `items.filter((x) => test(x)).map((x) => x.name)`.
- **Learn more:** [Python tutorial: list comprehensions](https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions) · [Fluent Python 2e example code, ch. 2](https://cdn.jsdelivr.net/gh/fluentpython/example-code-2e@master/README.md) (the book's own repo)

#### Expected values come from the spec (industry terms: **test oracle**, **mutation testing**) · new
The concept card is in the B-fix above. In drill A, you break your function on purpose to see that the test notices.

#### Review: `caplog` and its level, a test for the other side of a rule, `pytest` test naming, the exception handler (Days 003, 004, 006)

**0. Drill A (≈8 min):** [drill-a.md](drill-a.md). It writes `refused_field_names`, which the handler calls.
**1–4. Challenge (≈12 min):** [guide-a.md](guide-a.md): spec, red, green, docs.

**Done when:**
```bash
lab test a                                            # 40 passed
lab check a                                           # clean
bash challenges/day-008/check-arc42.sh                # only ok
openspec validate log-only-unknown-fields --strict    # valid
```

---

## Interview drill (optional, ≈5 min, outside the 30 min) · QA/SDET
> **A team's suite has 95% line coverage and is always green, but bugs still reach production. How do you find out whether the tests can actually catch bugs?**

Cover: coverage measures what *ran*, not what was *checked*; tautological tests and assertion-free tests; negative tests that pass because the code never ran; mutation testing (Stryker, mutmut) and the mutation score; reading where expected values come from; and seeing every new test red once. Evidence: today's B-fix and drill A step 3. Write your answer in `docs/interview/README.md` under "Practice answers".

**Coming next:** an exploratory session on the live home page (persona Maya, 20 min), then the first Playwright e2e scenario (C), in 30-minute parts, then the first CircleCI pipeline (it needs a free CircleCI account).

## After merging
Nothing. I archive `show-real-state-on-home` and `log-only-unknown-fields` in the next run.

**When you stop for the day:** `lab feedback` (2 min). Tell it how long the warm-up took, too.
