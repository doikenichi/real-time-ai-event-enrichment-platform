# Day 009 — Review

**In one line:** both parts done. Your session found a real question, and your B-fix is clean. Next time: shorter texts from me, and a 15-minute warm-up from you.

## Warm-up
No warm-up results were recorded for Day 009 (`warmup_minutes` 0). That's fine: those topics come back in today's warm-up. Keep it to 15 minutes, then `lab start`.

## What went well
- **B-fix:** `web/dashboard/lib/service-address.ts` line 1 now holds the spec's address as plain text. One setting per value. All 28 tests still pass: a real refactor.
- **README:** `web/dashboard/README.md` now says *when* "Unavailable" shows. True and short.
- **Session sheet:** `docs/testing/exploratory/sessions/day-009.md` has 5 notes, all in the "did → saw" form, and a full PROOF debrief. Your "Outlook" gives a good next charter (recovery: stopped → ready).
- **Bug → issue → scenario name:** you did the full loop (#34), like a working tester.
- **Interview answer:** the camera-health answer is strong. "Unsupervised anomaly detection", "a baseline first" and "the metric follows the cost of each mistake" are exactly the words interviewers listen for.

## Your question: is "stalled → Unavailable" a bug? (#34)
You said today's testing idea was hard to follow. Here it is in four lines:

1. In `stalled` mode, ingest-api's *own* check takes 5 s.
2. ingest-api gives its check only 0.8 s. Then it gives up and answers **503 "not ready"**.
3. The dashboard gets that 503 in time and shows **"Unavailable"**, as the spec says.
4. So ingest-api is up, but it can't do its job. "Unavailable" is true for Maya.

```mermaid
sequenceDiagram
  participant Dashboard
  participant API as ingest-api
  participant Check as its check
  Dashboard->>API: GET /readyz (waits 1 s at most)
  API->>Check: are you ok? (waits 0.8 s at most)
  Note over Check: stalled: needs 5 s
  API-->>Dashboard: 503 after 0.8 s
  Note over Dashboard: Unavailable
```

**My advice:** not a bug. Kubernetes does the same: a probe that runs out of time counts as a failure. "Unknown" means *"we have no answer yet"*. But your second question is a good one: stalled, not ready and stopped all look the same. Telling Maya *why* is a feature idea, not a fix. I added it to the feature list as a parked idea. You decide: close #34 with "works as specified", or reply `feedback: keep #34` on the PR.

## Issues
1. **No times in the notes.** Write `19:02` before each note. Times show what took long (your setup took 40%).
2. **The README points at `challenges/day-009/stack.sh`.** Challenge folders are for one day. Fine for now; when the healthy e2e scenario starts ingest-api, the README can point at `lab test e2e` instead.
3. **The B-fix commit had no test change.** Correct for a refactor (tests stay the same). Say so in the commit message next time: `refactor: …`.

**Security and privacy:** no secrets, no new inputs, synthetic data only. Clean.

## Reference solution
Both parts are done, so there's no new reference. Your B-fix matches the answer sheet `lab answer b-fix 009`.

## Industry insight
Teams split "is it up?" from "why not?". The status light stays simple (green, red, grey). The reason goes one click deeper ("not ready: database slow"). Look at any cloud status page: one word on top, details below.

## Pace
| Part | Planned | Reported | Commits | Factor |
|---|---|---|---|---|
| C-explore | 20 | 60 | 33 | 3.0 (vs the 20-min box) |
| B-fix | 8 | — | 30 | ≈ 30 (expert 1 min) |

- No timer again (`lab start` wasn't run). One answer sheet opened (Day 008's B-fix): a hint, not a failure.
- Energy low, clarity 1. Your words: *"too lengthy and hard to follow"*. **Fixed today:** Day 010's README is half the length, steps are 1–2 lines, and each file has one idea.
- **Going faster, try next:** run `lab start 010` first, so the timer measures, and I size the days from real minutes.

## Learning progress
- **Applied:** a refactor with tests green; the session format (charter, notes, PROOF).
- **Needs practice:** what a timeout means in a chain of services (above); times in session notes.
- **Levels:** unchanged (A 2, B 1, C 2). C goes up after two clean challenges with few hints.
