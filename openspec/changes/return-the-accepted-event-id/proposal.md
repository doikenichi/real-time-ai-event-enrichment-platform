# Return the accepted event's id

> Planned for Day 006, drill A and challenge A (feature **F1**, wave 1, journey step **J2**). Found by reading the 202 answer during the Day 005 review: the exploratory session saw it and passed it.

## Why
At 02:14 the back-door camera's detection reaches Watchful (J2). Dev's camera simulator needs to know *which* detection was accepted, so it can log it, retry safely, and later follow it through Kafka by its id. Today `POST /events` answers `202` with `{"event_id ": "123"}`: a key with a trailing space and an id that belongs to no detection. A client reading `body["event_id"]` crashes, and a client that doesn't crash is told the wrong id. The only test checks the status code, so the body could be anything.

The `event_id` is the camera's own id for the detection (a UUID it generated). Echoing it back is the first step toward deduplication: the same id sent twice is the same detection (Phase 1, idempotent consumer).

## What changes
- A Pydantic model `EventAccepted` describes the 202 answer: exactly one member, `event_id` (drill A)
- `POST /events` returns an `EventAccepted` built from the detection it accepted. FastAPI uses the route's return type as its **response model**: it validates, serializes and documents the answer (challenge A)
- The 202 answer is checked as a whole body, not only by its status code

## Out of scope
- Detecting a repeated `event_id` (Phase 1, with PostgreSQL and the idempotent consumer)
- A status monitor link (`Location`) in the 202 answer, as RFC 9110 suggests for long-running work (later, when events are processed asynchronously through Kafka)

## Impact
- Capability: `event-ingest` (modified requirement)
- Code: `services/ingest-api/src/ingest_api/events.py` (`EventAccepted`), `services/ingest-api/src/ingest_api/app.py` (the route)
- Contract: `docs/contracts/openapi.yaml`, the `202` response gets a body schema
