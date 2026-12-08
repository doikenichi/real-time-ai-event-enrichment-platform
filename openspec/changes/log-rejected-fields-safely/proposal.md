# Log rejected fields safely

> Planned for Day 004, challenge A. It came from the learner's Day 002 interview answer ("ignore it to be fault tolerant, and log the issue as a warning to a monitoring tool"), and from the mentor's feedback on it: a log of a rejected identity field must never contain the field's value. The response side (`POST /events`, 202 and 422 problem details without values) moved to Day 003's `accept-camera-detections`, so each day fits the learner's pace.

## Why
After Day 003, a producer that sends `face_embedding` gets a clear `422`, but nobody operating Watchful sees it happen, and schema drift goes unnoticed. The obvious fix, logging the rejected payload, would copy identity data into the logs and the monitoring stack. That would break ADR-0007 in the place nobody reviews.

## What changes
- Each refusal of an unknown field writes one structured warning log: the event (`detection_rejected`), the refused field names and the reason, and never any field value
- A test proves that the value of a refused identity field appears in no captured log record

## Out of scope
- A metric counter for refused fields (Phase 4, with OpenTelemetry metrics), and structlog (Phase 4); the standard library's `logging` is used for now
- Stripping identity keys from third-party payloads (F6, wave 2)

## Impact
- Capability: `event-ingest`
- Code: the validation error handler in `services/ingest-api/src/ingest_api/app.py` (from Day 003)
- Docs: arc42 §8 (cross-cutting concepts: logging without personal data)
