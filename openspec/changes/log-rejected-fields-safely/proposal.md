# Log rejected fields safely

> Planned for Day 003, challenge A. It came from the learner's Day 002 interview answer ("ignore it to be fault tolerant, and log the issue as a warning to a monitoring tool"), and from the mentor's feedback on it: a log of a rejected identity field must never contain the field's value.

## Why
`CameraDetection` refuses unknown fields (Day 002). When `POST /events` arrives, a producer that sends `face_embedding` gets an error, but nobody operating Watchful sees it happen, and schema drift goes unnoticed. The obvious fix, logging the rejected payload, would copy identity data into the logs and the monitoring stack. That would break ADR-0007 in the place nobody reviews. FastAPI's default `422` body has the same problem: each validation error includes an `input` field, so the refused value would be echoed back to the client.

## What changes
- `POST /events` accepts a `CameraDetection` and answers `202 Accepted`
- A detection with unknown fields gets `422` RFC 9457 problem details that name the refused fields, never their values
- Each refusal writes one structured warning log: the event (`detection_rejected`), the refused field names and the reason, and never any field value
- A test proves that the value of a refused identity field appears in neither the response nor the logs

## Out of scope
- A metric counter for refused fields (Phase 4, with OpenTelemetry metrics), and structlog (Phase 4); the standard library's `logging` is used for now
- Stripping identity keys from third-party payloads (F6, wave 2)

## Impact
- Capability: `event-ingest` (the first capability spec named in ROADMAP Phase 0)
- Code: `services/ingest-api/src/ingest_api/app.py`
- Docs: `docs/contracts/openapi.yaml`, the first path (`POST /events`, 202 and 422)
