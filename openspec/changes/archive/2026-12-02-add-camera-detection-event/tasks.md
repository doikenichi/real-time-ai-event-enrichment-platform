# Tasks

## 1. Spec
- [ ] 1.1 Add the "timestamp without a time zone" scenario; `openspec validate add-camera-detection-event --strict` passes

## 2. Tests (red)
- [ ] 2.1 The starter tests in `services/ingest-api/tests/test_events.py` run and fail
- [ ] 2.2 Write the test for the time-zone scenario

## 3. Code (green → refactor)
- [ ] 3.1 `CameraDetection` in `ingest_api/events.py`, with field constraints
- [ ] 3.2 `extra="forbid"` (privacy) and `frozen=True` (an event never changes after it happened)
- [ ] 3.3 `lab check a` is clean (ruff and mypy --strict)

## 4. Docs
- [ ] 4.1 `docs/contracts/schemas/camera-detection.v1.json`, generated from the model
