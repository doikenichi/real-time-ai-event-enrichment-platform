# Day 002 review

Reviewed on 2026-12-01 (Alberta time) from PR #15, **rebase-merged** into `main` (your first PR that kept every commit: `c98a957` … `1c778a8`, 18 commits). What was checked and how:
- **A, the event tests:** run in the mentor sandbox with Pydantic 2.13 on Python 3.13: **7 passed**. FastAPI can't be installed there, so `test_health.py` was reviewed by reading it. Run `lab test a` to confirm.
- **B:** reviewed by reading (npm isn't reachable from the sandbox).
- **C:** checked live through the GitHub REST API: `scripts/check-repo-baseline.sh` → **All checks passed (14)**, and `check-drill-c.sh` passes.

| Challenge | Status | In one line |
|---|---|---|
| A: `CameraDetection` + liveness fix | **partial** | the liveness regression test is textbook, and the model refuses identity fields. But a typo makes the time-zone test pass for the wrong reason, so naive timestamps are still accepted, and `label` accepts any word. It's today's drill A. |
| B: home page shows service status | **done** | the page, the list, the `key`, both tests and the README are in. Small fixes to the README and the living spec. |
| C: rebase merges only | **done** | the setting, the ruleset and the file in git all say `rebase`, and the baseline script checks both. The "how changes land" paragraph went into the challenge README instead of the root README (my instructions were ambiguous). A 5-minute fix today. |

You did the whole day in one evening, opened two hints each for A and B, and no answer sheets. That's real progress from Day 001.

---

## A: the `CameraDetection` event, and the liveness fix

### What went well
- **The regression test is exactly right.** `tests/test_health.py:45-56` (`test_liveness_never_runs_readiness_checks`) has a spy whose notebook is `checks_called`, and it asserts on the notebook as well as the status code. The red commit (`c98a957`) comes before the green one (`244a9f8`), which is the evidence a reviewer looks for.
- **`/livez` is now honest.** `app.py:27-34` returns a constant `{"status": "alive"}` and never touches `readiness_checks`.
- **You adopted `TaskGroup`** from the Day 001 review (`app.py:41-44`), with its numbered comments, and the success answer now uses `application/json`.
- **Privacy by design works.** `extra="forbid"` refuses `face_embedding`, `person_name` and `plate_number`, and the test checks the *reason* (`extra_forbidden`), not just "some error".
- **The contract is published:** `docs/contracts/schemas/camera-detection.v1.json` has `"additionalProperties": false`.
- **The spec, test and code now agree on one time budget** for a hung readiness check (1 second, with 0.8 s in the code), and both finished changes are archived.

### Issues
1. **Correctness (must-fix): the time-zone test passes for the wrong reason.** `test_events.py:57` sends the key `"observed_at "`, with a **space at the end**. That's an unknown field, so `extra="forbid"` rejects it, and the test is green. But the model still uses a plain `datetime` (`events.py:14`), which **accepts** `"2026-11-30T02:14:05"`. I ran it: the naive time is accepted, with `tzinfo=None`. The commit history shows it: "timestamps need a time zone" (`0e1146a`) changed only the test, and it was green straight away. The guide's step 6 expected **1 failed** first. A test that was never red hasn't proved anything yet. → **Today's drill A.**
2. **Correctness: `label` accepts any word.** The spec allows `person`, `vehicle`, `animal` or `package`, but `label: str` accepts `"banana"`. This one is partly **my instruction error**: guide-a's step 3 showed `Literal` in the pizza example, then said "for now, use plain types", and no later step came back to it. No test covered it either, which is why it slipped through. → Today's drill A, with a failing test provided.
3. **Small: `camera_id` has no length limits.** Step 4 asked for `min_length=1` and a maximum (64). An empty camera id is accepted today. → Also in drill A.
4. **Spec: the time-zone scenario isn't in the spec.** The TODO is still in `openspec/changes/add-camera-detection-event/specs/event-schema/spec.md`, and the change isn't archived. Spec first, then test. → Drill A, step 1.
5. **Style:** `model_config = {"extra": "forbid", "frozen": True}` works, but `ConfigDict(extra="forbid", frozen=True)` is the documented form. Your editor and mypy then catch a typo such as `"forbidden"`.
6. **Small, on `app.py`:**
   - `ERROR_RESPONSE` is one `JSONResponse` object, created once and shared by every request. It works today, but a response object is meant to be used once: a middleware that adds a header would change it for every later request. A small function that *builds* the response is safer.
   - The 200 body still has problem-details fields (`"type": "about:blank"`, `"title": "success"`). Problem details are for errors only; a success can be as small as `{"status": "ready"}`. (This is in `skills_to_reinforce`, and today's challenge practises it again.)
   - In the archived spec, "the service does not responds `504`" should read "responds `503`", since the code answers 503.

### Reference solution (for the partial part)
The full line-by-line version is `lab answer drill-a 003` (read it **after** today's drill). In short, the fix is two types and one key:
```python
class CameraDetection(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    event_id: UUID
    camera_id: str = Field(min_length=1, max_length=64)
    label: Literal["person", "vehicle", "animal", "package"]
    confidence: float = Field(ge=0, le=1)
    observed_at: AwareDatetime
```
- `Literal[...]` lists the only allowed words, like the TypeScript union type `ServiceState` you wrote in B.
- `AwareDatetime` is Pydantic's datetime that **requires** an offset such as `-06:00`. The error type is `timezone_aware`.
- The test's key must be exactly `"observed_at"`. The safest habit is to assert the **reason** too: `error.value.errors()[0]["type"] == "timezone_aware"`. A typo then fails the test (the reason would be `extra_forbidden`), instead of hiding.

---

## B: the home page shows service status

### What went well
- **The page is real:** `app/page.tsx` has the `Watchful` heading and `MONITORED_SERVICES.map(...)` with `key={service.name}`, and the template is gone.
- **Your scenario test is well built.** `page.test.tsx:29-38` uses `getAllByRole("status")`, compares the count with `MONITORED_SERVICES.length`, and uses a `Set` to prove there are no duplicates. A `Set` for uniqueness is a technique many developers don't reach for.
- **The Day 001 "unknown" scenario is fixed:** "unknown" now means "before the first result", and "unresponsive" means "Unavailable", with the exact words quoted.
- **The README** says how to run and test the app with `lab` commands.

### Issues
1. **"None missing" isn't fully proved.** Count plus uniqueness can still pass if the page shows the *wrong* names (two services, both misnamed). Compare the names themselves:
   ```ts
   expect(new Set(serviceNames)).toEqual(new Set(MONITORED_SERVICES.map((s) => s.name)));
   ```
2. **The README names a state that doesn't exist.** "healthy", "degraded" — the states are Healthy, Unavailable and Unknown (`lib/service-state.ts`). Docs that disagree with the code mislead the next reader. Copy the words from `STATE_LABELS`.
3. **The living spec has leftovers.** `openspec/specs/dashboard-status/spec.md` still has the TODO comment and "Purpose: TBD", and "the service `ingest-api` have not yet replied" should be "has not yet replied". Replace the Purpose with one line, for example: "How Watchful shows Maya whether its own services are working."
4. **Small:** `MONITORED_SERVICES` could be `readonly MonitoredService[]`, so no component can push to it by accident.

### UX checklist (Norman, `docs/ux/PRINCIPLES.md`)
- **Discoverability:** ✓ the status is now on the first page Maya sees.
- **Feedback:** ✓ the state is in words ("Unknown" until the first result), not colour alone (WCAG 1.4.1).
- **Conceptual model:** the heading says *Watchful*, the product, rather than a technical name. Good.
- Next time this grows (real readiness data), "Unknown" should change to a result within a few seconds. Feedback that never updates stops being feedback.

---

## C: rebase merges only

### What went well
- **Checked live:** `allow_squash_merge: false`, `allow_merge_commit: false`, `allow_rebase_merge: true`, and the ruleset's `allowed_merge_methods` is exactly `["rebase"]`. The proof is PR #15 itself: all 18 commits are on `main`.
- **The baseline script got two real checks** (`check-repo-baseline.sh:34-36`), and you refactored it to fetch the rules once (`rules_json`) and query it twice with `jq`. That's the drill's concept applied beyond the drill.
- **The ruleset file was applied with `PUT`** (your `docs/notes.txt` shows the command), so the file in git is the source of truth.
- **The spec scenario splits one long THEN into three `AND`s.** Each line is now one checkable fact.

### Issues
1. **The docs paragraph is in the wrong file.** It went into `challenges/day-002/README.md`, under the instructions, instead of the root `README.md`. **That's my instruction error:** "`README.md`, Security" didn't say *which* README. Fixed in the guide format: file paths are always written from the repo root. → Today, 5 minutes: move it (C-fix in the Day 003 README).
2. **Your scenario has no automated check.** "The local ruleset file declares only rebase merges" is a spec scenario, so something should test it. A one-line check in the baseline script would do, using `jq` on the file:
   ```bash
   check "the ruleset file in git allows only rebase merges" \
     "$(jq -r '[.rules[] | select(.type == "pull_request") | .parameters.allowed_merge_methods] == [["rebase"]]' .github/rulesets/protect-main.json)"
   ```
   Optional today; it's in the C-fix as a stretch.
3. **`docs/notes.txt`:** handy as your scratchpad, and it contains no secrets. Personal notes usually go in a git-ignored file (or `docs/reading-notes/`) so the docs folder stays for readers.
4. **Commit messages:** four without `day-002:` ("feedback A", "feedback b", "updated security spec", and `lab save "README: how changes land"`, where the whole command became the message). `lab save` is a terminal command: run `lab save "README: how changes land"` in the terminal, not inside `git commit -m`.

---

## Industry insight
**"Was it ever red?"** is a question senior reviewers ask about every new test. A test that goes green on the first run might be testing nothing, like your `"observed_at "` key. Teams guard against it in three ways:
1. **See it fail first.** That's the point of the red step in TDD, and why the red commit matters in review.
2. **Assert the reason, not just "an error happened".** `pytest.raises(ValidationError)` catches *any* validation error, including the wrong one. Checking `errors()[0]["type"]` or `["loc"]` pins it down.
3. **Mutation testing.** Tools such as `mutmut` (Python) and Stryker (TypeScript) change the code on purpose (for example, `AwareDatetime` → `datetime`) and check that some test fails. Here, no test would have failed. In a consulting conversation, "your coverage is 90%, but your mutation score is 40%" is how you show a client that green doesn't mean tested.

Today's interview drill asks you to explain exactly this.

## Pace
Sources: `FEEDBACK.md` (A and B), `sessions.log` (one timer session, 104 min), and `python3 scripts/pace_report.py --pr 15 --day day-002`.

| Challenge | Planned at your pace | Expert estimate | Reported | Timer | Measured from commits | Pace factor vs expert |
|---|---|---|---|---|---|---|
| A (+ drill) | 30 min | 15 min | "almost an hour or more" → **60** | started after drill A | 56 min | **4.0** |
| B (+ drill) | 17 min | 8.5 min | **76 min** | | 74 min | **8.9** |
| C (+ drill) | 12 min | 6 min | not reported | | 18 min | **3.0** |
| Day | 59 min | 29.5 min | ≈ 154 min | 104 min | 181 min active | **5.2** |

- **A calibration error on my side.** Day 001's factor of 2.0 was measured against estimates that *already* included the guide (50 min for A). Day 002 then applied 2.0 to *expert* estimates (15 min for A). That's two different baselines, so Day 002 was planned at about half your real time. Measured against the same expert baseline, Day 001 was **4.9** and Day 002 is **5.2**. They agree, which is good news: your pace is steady and predictable.
- **Planning factor for Day 003: 5.0** (the average of 4.9 and 5.2). 60 minutes at your pace is about 12 expert minutes, so **today is one guided challenge with its drill, plus a 5-minute fix**. B and C wait their turn.
- **B's 76 minutes** include the Day 001 carry-over and the archive step you missed (you said so in FEEDBACK). Missing one instruction cost real time, so today's guide puts every "do this once" step in the fast path, with a check.
- **Timer:** `lab start` ran at 03:03, but your first commit was at 02:01. Drill A wasn't timed. Start the timer **before** the drill.
- **TDD signals:** 3 test-only (red) commits, and 4 code commits without tests. One "red" (`0e1146a`) was never red, see A.
- **Friction:** 4 messages without the `day-002:` prefix, 6 edits to challenge files (FEEDBACK and the session log: expected).
- **Answer sheets opened:** none. **Hints opened:** 2 for A, 2 for B.
- **Instruction errors fixed:** (1) guide-a never asked you to make `label` a `Literal` (now a step in drill A); (2) "README.md, Security" didn't say which README (paths are now always written from the repo root); (3) you asked for more on `pytest.mark.parametrize`: today's guide has a worked example of it on a different problem, and the warm-up has a question on it.
- **"Going faster" fix to try next:** run `lab start 003` *before* opening the drill, and keep `lab watch a` open in a second terminal, so you see the red happen.

## Learning progress
- **Applied without help:** the spy (and beyond: you asserted on the notebook *and* the status), `TaskGroup` from the review, `getAllByRole` with a `Set`, `jq` on saved JSON, and an idempotent `PUT`.
- **Needs more practice:** seeing red before green (A), asserting the *reason* for a failure, and problem details only for errors.
- **Levels:** A stays at **1** (partial, partly from my instruction gap). B stays at **1** (Day 001 was partial; it moves up after two done in a row). C moves up to **3** (hinted): two done challenges in a row with few hints. The concept ladder in `docs/learning/README.md` is updated.

## Interview drill
No answer was written for Day 002 in `docs/interview/README.md`. You *did* answer it on Day 002 itself (reviewed there on 2026-11-30), and today's challenge builds it. When it's done, add "refused fields are named in problem details without their values" to the evidence table.
