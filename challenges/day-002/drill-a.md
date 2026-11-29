# Practice drill A: a bug from review becomes a failing test first (≈8 min at your pace)

The warm-up for Challenge A is a real fix to the product. Yesterday's review found that `/livez` runs the readiness checks (see `challenges/day-001/REVIEW.md`, A, issue 1). The tests stayed green because none of them checked *whether the checks were called*. Today you fix it the way professional teams fix every bug: **write the test that fails because of the bug, then fix the code.** That test is a **regression test**. It stays in the suite forever, so the bug can't come back.

**Concepts:** red → green (review), fakes (review), and a **spy**, which is new: a fake that remembers that it was called.
**Answer sheet:** `lab answer drill-a`, after you've tried.

## 1. The idea: a spy (2 min, reading)
A fake answers with a fixed value (`ready` always says `True`). A **spy** also **writes down** that it was called, so the test can check *afterwards* what happened.

An example on a different problem: a doorbell that must **not** wake the baby.
```python
async def test_the_doorbell_never_wakes_the_baby() -> None:
    wake_ups: list[str] = []          # the spy's notebook, empty at the start

    async def baby_monitor() -> bool:  # the spy: it records every call
        wake_ups.append("woken")
        return True

    house = build_house(monitor=baby_monitor)
    await house.ring_doorbell()

    assert wake_ups == []              # nobody called the monitor
```
The assertion is on the **notebook**, not on the doorbell's answer. That's the gap in yesterday's liveness test: it only checked the answer (200).

## 2. Your turn: red (3 min)
In `services/ingest-api/tests/test_health.py`, add a test named **`test_liveness_never_runs_readiness_checks`**:
- a spy readiness check that records each call
- build the client with `client_for(your_spy)`, and call `GET /livez`
- assert the status is 200 **and** the spy was never called

**Check:** `lab test a liveness`. **Expected:** `1 failed, 1 passed`. Your new test fails with an assertion like `assert ['called'] == []`. That's the bug, caught.
**Commit:** `lab save "failing regression test: liveness runs readiness checks"`. This red commit is the evidence the review looks for.

## 3. Green (2 min)
Change `/livez` in `app.py` so it returns a small constant answer, such as `{"status": "alive"}`, and never touches `readiness_checks`. Delete the stale comments while you're there.

**Check:** `lab test a` → **5 passed**. **Commit:** `lab save "liveness never runs readiness checks"`

## 4. Make the spec, test and code agree (1 min)
In `openspec/changes/add-service-health-probes/specs/service-health/spec.md`:
- add `- **AND** no readiness check is run` to the liveness scenario
- rewrite your hang scenario with **one** time budget, the same one the code and the test use (for example: a check that never answers → `503` problem details **within 1 second**). Fix the "25-second" comment in the test too.

Then archive the change, which is finished now: `openspec validate add-service-health-probes --strict && openspec archive add-service-health-probes -y`.

<details><summary>Hint 1: where the notebook lives</summary>Create the list <em>inside</em> the test, before the spy function. The spy can append to it because it's defined in the same test.</details>
<details><summary>Hint 2: the assertion</summary><code>assert calls == []</code> (or <code>assert not calls</code>). Put it <em>after</em> the <code>async with</code> block, next to the status-code assertion.</details>
