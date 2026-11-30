# Tasks (Day 003, challenge A)

## 1. Spec
- [ ] 1.1 Add the "two unknown fields" scenario; `openspec validate log-rejected-fields-safely --strict` passes

## 2. Tests (red)
- [ ] 2.1 `POST /events` with a valid detection → 202
- [ ] 2.2 An identity field → 422 problem details naming the field (pytest `caplog` captures the warning)
- [ ] 2.3 The refused value appears in neither the response body nor any captured log record

## 3. Code (green → refactor)
- [ ] 3.1 `POST /events` takes a `CameraDetection` body
- [ ] 3.2 A handler for request validation errors: `extra_forbidden` errors become 422 problem details plus one warning, with names only

## 4. Docs
- [ ] 4.1 `docs/contracts/openapi.yaml`: `POST /events` (202, 422 problem details)
