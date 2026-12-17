# Name only unknown fields in the rejection log

> Planned for Day 008, challenge A (feature **F1**, wave 1, journey step **J2**; prepares F6). Carried over from the Day 004 review, issue 1.

## Why
The `detection_rejected` warning is meant for one thing: a camera sent a field the schema doesn't define, such as `face_embedding` (ADR-0007). Today the handler names the field of **every** validation error. A confidence of `1.5` writes `refused_fields: ["confidence"]`, a field the schema *does* define. A missing `camera_id` is reported as "refused", and a body that isn't JSON gives a character position as a field name. An alert on this log would fire on ordinary typos, and Dev (persona) would learn to ignore it.

## What changes
- The handler names only the fields of `extra_forbidden` errors, through a small pure function, `refused_field_names` (drill A)
- No `detection_rejected` record is written when no unknown field was sent
- The 422 answer itself doesn't change: it still lists every error

## Out of scope
- Logging other validation failures (a separate, counted metric belongs to Phase 4, observability)

## Impact
- Capability: `event-ingest` (modified requirement)
- Code: `services/ingest-api/src/ingest_api/rejections.py` (new), `services/ingest-api/src/ingest_api/app.py`
- Docs: arc42 §8.1 names the real tests
