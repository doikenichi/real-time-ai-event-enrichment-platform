# Tasks (Day 003, challenge A)

## 1. Spec
- [ ] 1.1 Add the "two unknown fields are both named" scenario; `openspec validate accept-camera-detections --strict` passes

## 2. Tests (red)
- [ ] 2.1 Copy the starter `tests/test_events_api.py` (setup script); see 4 tests fail
- [ ] 2.2 Write `test_two_unknown_fields_are_both_named`, and see it fail

## 3. Code (green → refactor)
- [ ] 3.1 `POST /events` takes a `CameraDetection` body and answers `202`
- [ ] 3.2 A handler for `RequestValidationError` answers `422` problem details with `errors` (pointer + reason), never the input

## 4. Docs
- [ ] 4.1 `docs/contracts/openapi.yaml`: `POST /events` (202, 422 problem details)
