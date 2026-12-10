# Limit the camera id's length

> Planned for Day 006, challenge C (feature **F1**, wave 1, journey step **J2**; it prepares F6). Bug #1 from the Day 005 exploratory session (`docs/testing/exploratory/sessions/day-004.md`): a very long `camera_id` is accepted.

## Why
`camera_id` has no length limit. A camera, or anyone who can reach `POST /events`, can send a 10,000-character id and get `202`. That id would travel into every log line, Kafka key and database row that names the camera (OWASP API4:2023, unrestricted resource consumption). An empty id is accepted too, and names no camera at all. Every string a service accepts needs an upper bound.

## What changes
- `camera_id` SHALL be 1 to 64 characters. 64 is generous for a camera name (`back-door`, `driveway-north`) and short enough for keys and log lines
- The rule is tested on its **boundaries**: 1 and 64 accepted, 0 and 65 refused, each with its reason

## Compatibility (DDIA ch. 5)
Tightening a published schema is a **breaking change for producers**: an id that was accepted yesterday is refused today. It's safe now because the only producer is the simulator you haven't written yet. From Phase 1, with Schema Registry, a change like this needs a new schema version or a compatibility check first.

## Out of scope
- Which characters a camera id may contain (a `pattern`); a later session can explore it
- Limits on the request body size (a server setting, Phase 5 hardening)

## Impact
- Capability: `event-schema` (added requirement)
- Code: `services/ingest-api/src/ingest_api/events.py`
- Contract: `docs/contracts/schemas/camera-detection.v1.json` (regenerated: `minLength`, `maxLength`)
- Tests: a regression test named after the bug, and a GitHub issue that links to it. The Gherkin `@regression` scenario follows when `tests/e2e` exists
