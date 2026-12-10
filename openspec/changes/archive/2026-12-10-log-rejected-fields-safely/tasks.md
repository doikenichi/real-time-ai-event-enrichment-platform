# Tasks (Day 004, challenge A)

## 1. Spec
- [ ] 1.1 Add the "two unknown fields are named in one log record" scenario; `openspec validate log-rejected-fields-safely --strict` passes

## 2. Tests (red)
- [ ] 2.1 `bash challenges/day-004/setup.sh` adds `test_an_identity_attribute_is_logged_without_its_value` (pytest `caplog`): one warning record named `detection_rejected`, with `refused_fields == ["face_embedding"]`, and the refused value in no record
- [ ] 2.2 Write `test_two_unknown_fields_are_named_in_one_log_record`, and see it fail

## 3. Code (green → refactor)
- [ ] 3.1 A module logger in `services/ingest-api/src/ingest_api/app.py`
- [ ] 3.2 The validation handler writes one warning with the refused field **names** only (`extra={"refused_fields": [...]}`), and only when there are unknown fields

## 4. Docs
- [ ] 4.1 arc42 §8 (`docs/architecture/README.md`): "Logging without personal data"
