# Add the camera detection event (schema v1)

## Why
Wave 1 (F1) starts with simulated cameras sending detections into the platform. Before anything is sent, the platform needs one agreed shape for "a camera saw something": a typed, validated event that producers and consumers share. Privacy by design (ADR-0007) starts here too. If the schema can't hold an identity attribute, no later stage can store one by accident.

## What changes
- `ingest_api.events.CameraDetection`, a Pydantic v2 model: `event_id`, `camera_id`, `label`, `confidence` and `observed_at`
- Validation at the boundary: confidence between 0 and 1, a known label, and a timestamp with a time zone
- Unknown fields are refused (`extra="forbid"`), so identity attributes such as `face_embedding` or `plate_number` can't enter
- The model's JSON Schema is published as `docs/contracts/schemas/camera-detection.v1.json`

## Out of scope
- `POST /events` (next: it accepts this model)
- Stripping identity keys from third-party payloads such as Frigate before validation (F6, wave 2)
- `CameraHeartbeat` and `Incident` (later in Phase 0)

## Impact
- New capability: `event-schema`
- New code: `services/ingest-api/src/ingest_api/events.py`
- Docs: the first JSON Schema in `docs/contracts/schemas/`
