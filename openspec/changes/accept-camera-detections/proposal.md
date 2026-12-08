# Accept camera detections

> Day 003, challenge A. It's the first half of what was planned as `log-rejected-fields-safely`: the **response** side. The **log** side (one warning with the refused field names, tested with `caplog`) stays in `log-rejected-fields-safely`, now planned for Day 004. It was split so that the day fits 60 minutes at the learner's measured pace (Day 002 review).

## Why
`CameraDetection` exists (Day 002), but nothing can send one to Watchful yet. Journey J2 starts when the back-door camera's detection arrives at `ingest-api`. FastAPI's default answer to invalid input is a `422` whose body copies each refused **value** into an `input` field. For a detection carrying `face_embedding`, that would send identity data back over the wire, and into any proxy or client log on the way (ADR-0007; OWASP API3:2023).

## What changes
- `POST /events` accepts a `CameraDetection` and answers `202 Accepted` (accepted for processing; nothing is stored or published yet)
- Every invalid detection gets `422` with RFC 9457 problem details (`application/problem+json`), and an `errors` extension: one entry per problem, with a JSON Pointer to the field (`#/face_embedding`) and a short, fixed reason
- No response ever contains a refused value (no `input`, no echo of the body)

## Out of scope
- The warning log for refused fields (Day 004, `log-rejected-fields-safely`)
- Duplicate detections with the same `event_id` (idempotency arrives with Kafka and PostgreSQL in Phase 1)
- Authentication of cameras (Phase 1 threat model)

## Impact
- Capability: `event-ingest` (the first capability spec in ROADMAP Phase 0)
- Code: `services/ingest-api/src/ingest_api/app.py` (the route and the error handler), reusing `ingest_api/events.py`
- Docs: `docs/contracts/openapi.yaml`, the first path (`POST /events`: 202 and 422)
