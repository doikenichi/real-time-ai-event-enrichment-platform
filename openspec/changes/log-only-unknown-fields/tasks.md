## 1. Spec
- [x] 1.1 (mentor) The requirement says "only those", and the "invalid value" scenario
- [ ] 1.2 (you) Finish the last scenario's AND line

## 2. Drill A: the helper (day 008)
- [ ] 2.1 Red: `tests/test_rejections.py`
- [ ] 2.2 Green: `refused_field_names` in `src/ingest_api/rejections.py`
- [ ] 2.3 The mixed-errors test, then green

## 3. The handler (day 008)
- [ ] 3.1 Red: `test_an_invalid_value_writes_no_rejection_log`
- [ ] 3.2 Green: the handler calls `refused_field_names`, and logs only when the list isn't empty

## 4. Docs
- [ ] 4.1 arc42 §8.1 names tests that exist (`challenges/day-008/check-arc42.sh`)
