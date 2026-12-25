# Interview preparation: QA/SDET and full stack

Prepare for two kinds of roles at once:
- **QA / SDET / test automation:** how you test, find and prevent defects, and build test frameworks and quality gates
- **Full stack developer:** how you design, build, ship and operate features (for example the Foci Full Stack Developer role)

Many questions are asked in both kinds of interview, but a good answer shifts emphasis. **QA answers** lead with test strategy, risk, coverage, automation frameworks and defect prevention. **Developer answers** lead with design for testability, implementation choices and operating in production. This platform is your evidence for both.

The mentor adds one short **interview drill** to each day's challenge PR, tied to that day's work, and alternates between the QA and full stack angles. Write your answers here, and the mentor reviews them the next day.

## How to answer (structure)
1. **Frame:** restate the problem and the goal (for example "correctness under at-least-once delivery").
2. **Approach:** the method, from the top level down.
3. **Specifics:** concrete techniques and tools.
4. **Evidence:** a real example (from past work and from this platform): what you built, which bug a test caught, and the result.
5. **Trade-offs:** what you'd do differently at scale, or for a given client.

Aim for about 2 minutes spoken. Use STAR (Situation, Task, Action, Result) for behavioural questions.

---

## Q1. How would you approach testing a distributed, event-driven system?
*Discuss eventual consistency, duplicate events, retries, idempotency, downstream validation and observability.*
**Asked in:** both kinds of interview. **Core technology:** Kafka.

### My first answer (2026-11-26)
> I would start by understanding the event flow, service dependencies and expected state transitions. I would validate both individual services and end-to-end workflows, ensuring that events are processed correctly and downstream data remains consistent. I would also test failure scenarios, such as duplicate, delayed, missing and out-of-order events, validating retry mechanisms, idempotency and eventual consistency. Finally, I would use logs, metrics and correlation IDs to trace events and troubleshoot failures across services.

**What's strong:** the right areas, in a sensible order. **What to add:** name the delivery guarantee and the invariants; explain *how* each failure mode is made safe (idempotency keys, version checks, the DLQ); explain *how* you assert eventual consistency (polling with a timeout, not sleeps); explain *how* you validate downstream (store queries, reconciliation); and end with a concrete example.

### Strengthened answer (target version)
> **Model first.** I map the event flow (producers, Kafka topics, consumers, stores) and each entity's state machine. I write down the delivery guarantee per hop, usually at-least-once in Kafka, because consumers commit offsets after processing. Then I list the invariants that must always hold, such as "an order is charged at most once".
>
> **Duplicates and idempotency.** At-least-once means duplicates *will* happen: producer retries, consumer crashes before commit, rebalances, replays. So every consumer must be idempotent, using an idempotency key or a conditional upsert with a version. I test it by replaying the same event and by killing the consumer between processing and committing, then asserting there's exactly one effect. On the producer side, I check `enable.idempotence` and `acks=all`.
>
> **Retries.** Transient failures retry with exponential backoff and jitter, with capped attempts. Poison messages go to a retry topic and then a DLQ, without blocking the partition. I test that retries plus idempotency never create duplicate effects, and that the DLQ keeps the error in its headers and can be redriven.
>
> **Ordering.** Kafka only orders events within a partition, so the key choice matters. I test out-of-order and late events for the same key, and assert that version or sequence checks reject stale updates instead of last-writer-wins.
>
> **Eventual consistency.** I never use fixed sleeps. Tests poll for the expected state with a timeout tied to the SLO, check invariants along the way, and report the last observed state on failure.
>
> **Downstream validation.** I check the actual downstream state, meaning the database records and downstream topics, not just the API response. Reconciliation compares counts and checksums between stages, both as a test and as a monitored job.
>
> **Observability.** Every event carries a correlation id and trace context in its Kafka headers, so I can follow one event across logs and traces. Trace-based tests assert the path. Consumer lag, DLQ rate, retries and reconciliation mismatches are metrics with alerts.
>
> **Levels and automation.** Unit tests cover idempotent handlers and state machines. Contract tests cover schemas and Schema Registry compatibility. Component tests run each service against a real Kafka in Testcontainers. A few end-to-end tests cover the critical flows, and fault injection (Toxiproxy) runs in CI.
>
> **Example.** *[Past work: the failure you tested, the bug you found, the result.]* In my current platform, *[link the test that replays duplicates or reorders events]*.

**QA emphasis:** spend more time on the test strategy, the risk-based choice of failure scenarios, the fault-injection harness and the CI gates. **Developer emphasis:** spend more time on designing for idempotency (keys, outbox, versioned upserts), partition-key choice and the producer and consumer configuration.

### Evidence from this platform
| Technique | Where it's implemented |
|---|---|
| Idempotent consumer; duplicate replay test | *TBD (Phase 1)* |
| Crash before commit, and rebalance tests | *TBD (Phase 1)* |
| Out-of-order events with version checks | *TBD (Phase 1)* |
| Retry topic, DLQ and redrive | *TBD (Phase 1)* |
| Eventual-consistency polling helper | *TBD (Phase 1)* |
| Downstream validation and reconciliation | *TBD (Phase 2)* |
| Trace-based e2e test | *TBD (Phase 4)* |
| Fault injection (Toxiproxy) | *TBD (Phase 5)* |
| Regression test from a review finding (a spy proves liveness never calls dependencies) | `services/ingest-api/tests/test_health.py` (day 002) |
| Schema validation that refuses unknown and identity fields | `services/ingest-api/src/ingest_api/events.py`, `docs/contracts/schemas/camera-detection.v1.json` (day 002) |
| An exploratory session's bug turned into an issue and a boundary-value regression test | `services/ingest-api/tests/test_events.py`, `test_a_camera_id_outside_1_to_64_characters_is_refused` (day 006) |
| Asserting the whole response body against a response model, not only the status | `services/ingest-api/tests/test_events_api.py`, `test_each_detection_gets_its_own_event_id_back` (day 006) |
| A test that was green for the wrong reason, made red first and pinned to its reason (`timezone_aware`) | `services/ingest-api/tests/test_events.py` (day 002 review → day 003 drill A) |
| 422 problem details that point to fields and never echo refused values | `services/ingest-api/tests/test_events_api.py`, `docs/contracts/openapi.yaml` (day 003) |
| An allow-list tested on both sides (equivalence partitioning), after a bug the one-sided tests missed | `services/ingest-api/tests/test_events.py` (day 003 review → day 004 drill A) |
| Logs tested as an output: refused fields named, values in no record (`caplog`) | `services/ingest-api/tests/test_events_api.py`, arc42 §8 (day 004) |
| First exploratory session (charter, Antisocial tour, PROOF debrief) | `docs/testing/exploratory/sessions/day-004.md` (day 004, run on day 005) |
| A contract test that catches drift between the API description and the service | `services/ingest-api/tests/test_contract.py`, `docs/contracts/openapi.yaml` (day 007) |
| A server-rendered page checked against the real, assembled system (production build + real service, up and down), which caught a page frozen at build time | `challenges/day-007/check-home.sh`, `web/dashboard/components/live-service-status.tsx` (day 007) |
| A tautological test found and fixed: the expected value now comes from the spec, not the code (planned) | `web/dashboard/lib/service-address.test.ts` (day 008 B-fix) |
| A negative test (no log written) made red first, plus mutation testing by hand (planned) | `services/ingest-api/tests/test_events_api.py`, `test_rejections.py` (day 008) |
| A slow or unreachable dependency simulated with an injected fake (`vi.fn`), no real timeouts in unit tests | `web/dashboard/lib/fetch-service-state.test.ts` (day 005) |
| Exploratory session varying a dependency (ready, slow, stalled, not ready, down); a suspected bug traced to a 503 inside the readiness budget (works as specified) | `docs/testing/exploratory/sessions/day-009.md`, issue #34 (day 009) |
| First BDD e2e scenario in a real browser: same name as the spec scenario, `@smoke`, web-first assertion through the "Unknown" placeholder (planned) | `tests/e2e/features/home.feature`, `tests/e2e/steps/dashboard.steps.ts` (day 010) |

---

## Practice answers
Write your drill answers here, newest first. The mentor reviews them in the next day's `REVIEW.md`.

### Day 010 (full stack): a placeholder first, then slow real data: an e2e test that is never flaky?
> *Your answer here.*

### Day 009 (ML/AI system design): notice a camera that is quietly failing, before Maya does?
> A heartbeat only proves the camera is on, not that it sees anything useful, so I watch the detections themselves.
> - **Requirements:** catch quiet failures (lens covered, camera moved, spider web, night mode stuck) within a few hours. These alerts go into a morning summary, not a night-time push, so Maya can tolerate some false alarms.
> - **Framing:** unsupervised anomaly detection on each camera's own history. There are no labelled "broken camera" examples, and every camera has a different normal.
> - **Feature:** detection rate per hour, compared with the same hour and weekday over the last 4 weeks (daily and weekly seasonality). Later: average confidence and frame brightness.
> - **Baseline model:** a z-score per camera. Flag if |z| > 3 for 3 windows in a row, in both directions: a drop (covered lens) or a spike (a web moving in the wind). At night, use wider windows because the counts are small.
> - **Better model, only if needed:** an isolation forest over several features together, if evaluation shows the z-score misses failures that only appear in combinations.
> - **Evaluation:** recall and time to detect come first, because a missed camera fails silently. Offline: replay past incidents and staged failures. Online: Maya's confirm/dismiss clicks measure precision, and failures she reports herself are the misses.
> - **Monitoring:** the 4-week baseline rolls forward, so seasonal changes such as darker winter evenings don't trigger alerts.
>
> Same lesson as today's session: "the service says ready" isn't "the service is working".

**What I got wrong first (worked out with the mentor, 2026-12-22):**
- I said "classification ML". Classification is supervised and needs labelled examples of broken cameras, which we don't have. The right term is **unsupervised anomaly detection**.
- I jumped straight to the model. The MLSDI framework starts with requirements and a **simple baseline rule**, and adds ML only if the numbers justify it.
- I compared only the same hour of day. The **same weekday** matters too (Saturday isn't Tuesday).
- I thought evaluation meant a "p-score". The p-value is a statistics idea that sits inside the detector. Evaluation uses **precision, recall and time to detect**.
- I picked recall correctly, but the reason matters: the metric follows **the cost of each mistake**. Here a false alarm is cheap (a summary line), and a miss is expensive. For night-time intruder alerts (day 006) it's the other way round, so precision wins there.

### Day 008 (QA/SDET): 95% coverage, always green, bugs still reach production: can the tests catch bugs?
> *Your answer here.*

### Day 007 (full stack): data from a service that is sometimes slow and sometimes down: what does the user see?
> *Your answer here.*

### Day 006 (ML/AI system design): which detections deserve to wake Maya?
> *Your answer here.*

### Day 005 (QA/SDET): test "service down" and "service slow" at every layer, without real timeouts?
> *Your answer here.*

### Day 004 (full stack): log the whole request body at DEBUG, "only in development"?
> *Your answer here.*

### Day 003 (QA/SDET): a new test is green on its first run. Is it green for the right reason?
> *Your answer here.*

### Day 002 (full stack): an unknown field such as `face_embedding`: reject, ignore or strip?
> It depends on the contract. Reject it if the contract says the schema must always be aligned; or ignore it, to be fault tolerant, and log the issue as a warning to a monitoring tool.

**Mentor feedback (2026-11-30):**
- **Strong:** "it depends on the contract" is how a senior answer starts, and pairing tolerance with monitoring shows you think about operations, not only code.
- **Missing: identity data changes the answer.** `face_embedding` is identity data (ADR-0007). Ignoring it means it already crossed your boundary, and logging the payload would copy face data into the monitoring tool, which is a privacy breach. Log the **field name**, the producer and a counter metric, **never the value**.
- **Missing: where in the pipeline.** Be strict at your own ingest boundary (`extra="forbid"`: producers find out in their contract tests), tolerant further downstream (the *tolerant reader* pattern, for schema evolution), and *strip* known identity keys in an adapter for third-party sources such as Frigate (F6).
- **Missing: how to test it.** A test for the `extra_forbidden` rejection (Day 002); a test that the warning names the field but doesn't contain its value; producer/consumer contract tests; and later, Schema Registry compatibility checks in CI.
- **Shape it in 4 beats:** depends on the contract and the boundary → identity fields are part of the contract → every path is observable, safely → how it's tested. About 60–90 seconds spoken.
- **Not built yet:** safe logging of rejected fields is planned as Day 003, challenge A (`log-rejected-fields-safely`). After it, add it to the evidence table.

### Day 001 (QA/SDET): test strategy for a brand-new microservice with no tests
> *Your answer here.*

---

## Question bank (the mentor adds to it)

### Asked in both
- A new test is green on its first run. How do you know it's green for the right reason, and what stops such tests from reaching `main`? *(day 003, QA/SDET)*
- How do you guarantee exactly-once processing with Kafka, and what are its limits?
- How do you test eventual consistency without flaky tests?
- How do you load-test an event-driven pipeline end to end?
- How do you test an AI agent that calls tools?
- How do you secure a CI/CD pipeline and the software supply chain?

### QA / SDET focus
- You join a team that has a brand-new microservice with no tests. How do you build its test strategy, and what do you automate first? *(Day 001)*
- Your UI shows a service's health by calling its `/readyz`. How do you test the "service is down" and "service is slow" cases at each layer (unit, integration, e2e), without waiting for real timeouts in every test? *(Day 005)*
- A team's suite has 95% line coverage and is always green, but bugs still reach production. How do you find out whether the tests can actually catch bugs? (tautological and assertion-free tests, negative tests that pass because nothing ran, mutation testing and the mutation score) *(Day 008)*
- How do you build a test strategy for a new microservice? What goes in each layer of the pyramid, and why?
- How would you design a test automation framework for REST APIs plus Kafka events?
- How do you deal with flaky tests? Which root causes have you found?
- How do you decide what to automate, and what not to?
- How do you do contract testing between services?
- How do you test data integrity across services and databases?
- How do you set and enforce quality gates in CI?
- Tell me about a critical defect you found before production (STAR).
- How do you run an exploratory testing session, and how do you make it accountable? (charters, time boxes, tours, debriefs, turning findings into automated regression tests)
- How would you explore an event-driven system that has no UI? (follow one event by correlation id, vary duplicates, order and faults, watch traces and topics)

### Full stack focus
- A producer sends your API an event with a field your schema doesn't define, such as `face_embedding`. Reject, ignore or strip it? How do you decide, and how do you test it? *(Day 002)*
- A teammate wants to debug refused events by logging the whole request body at `DEBUG`, "only in development". What do you say, and how do you make the safe path the easy one? *(Day 004)*
- Your page needs data from a service that sometimes takes a second, and is sometimes down. What does the user see in each case, and where does the code decide it? *(Day 007)*
- Your page shows a placeholder first, then the real data from a slow service. How do you write an e2e test for it that is never flaky? (web-first assertions that retry, user-facing locators, a controlled dependency, no sleeps) *(Day 010)*
- How would you design an idempotent API?
- How do you choose a Kafka partition key, and what goes wrong with a bad one?
- How do you stream live updates to a web UI (SSE vs WebSockets), and how do you test it?
- How do you design a service to be testable (ports and adapters, dependency injection)?
- How do you handle schema evolution across producers and consumers?
- How do you explain an architecture trade-off to a non-technical client?
- Tell me about a production incident you debugged across services (STAR).

---

## ML / AI system design (MLSDI framework)
Asked in AI engineer and senior full stack interviews. Practise it weekly, using this platform as the example.

**Framework:** clarify requirements → frame it as an ML task (inputs, outputs, objective) → data preparation → model development (start with a baseline) → evaluation (offline, then online) → deployment and serving (latency, cost, inference optimization) → monitoring (drift, feedback loops).

### Drills
- Design the real-time AI event enrichment platform end to end. Where does a classical model beat an LLM? (MLSDI framework; DMLS ch. 6; AIE ch. 1)
- How would you detect and handle data distribution shift in the enrichment pipeline? (DMLS ch. 8)
- How do you evaluate an LLM feature before and after launch? (AIE ch. 3–4; DMLS ch. 9)
- How would you cut inference cost by 5× without losing quality? (AIE ch. 9; IE)
- Design how Watchful decides which detections deserve to wake Maya at night: suppress false alarms, keep real intruders. Which metric matters more at 02:14, precision or recall, and what is the rule-based baseline? (MLSDI framework; DMLS ch. 6 and 8) *(day 006)*
- Design camera-health monitoring for Watchful: how do you notice a camera that is quietly failing (online, sending heartbeats, but its detections stopped making sense) before Maya does? Anomaly detection on each camera's own history, a rule baseline first, and alert fatigue as the cost of false positives. (MLSDI framework; DMLS ch. 8) *(day 009)*
- Re-tell an MLSDI case study (for example harmful content detection, or a recommendation system) using this platform's components.
