# Tasks (Day 006, drill A and challenge A)

## 1. Drill A
- [ ] 1.1 `bash challenges/day-006/setup.sh drill-a`; see `test_the_accepted_answer_turns_the_id_into_text` fail on the import
- [ ] 1.2 `EventAccepted` in `services/ingest-api/src/ingest_api/events.py`; the test passes
- [ ] 1.3 Write `test_the_accepted_answer_has_no_other_members` (the other side of the rule), green

## 2. Spec
- [ ] 2.1 Add the scenario "each detection gets its own event id back"; `openspec validate return-the-accepted-event-id --strict` passes

## 3. Tests (red)
- [ ] 3.1 `bash challenges/day-006/setup.sh a` adds `test_the_accepted_answer_names_the_detections_event_id`
- [ ] 3.2 Write `test_each_detection_gets_its_own_event_id_back`; both fail on the body

## 4. Code (green → refactor)
- [ ] 4.1 The route returns `EventAccepted` (its return type is the response model)
- [ ] 4.2 `lab check a` (ruff and mypy) clean

## 5. Docs
- [ ] 5.1 `docs/contracts/openapi.yaml`: the `202` response has an `application/json` body with an `EventAccepted` schema
