# Tasks (Day 006, challenge C: the session's bug as a regression test)

## 1. Report
- [ ] 1.1 Open a GitHub issue for bug #1 (steps, expected, actual), and put its number in the session sheet's bug table

## 2. Spec
- [ ] 2.1 Add the scenario for an empty camera id; `openspec validate limit-camera-id-length --strict` passes

## 3. Tests (red)
- [ ] 3.1 `bash challenges/day-006/setup.sh c` adds the accepted side (green already: there is no limit yet)
- [ ] 3.2 Write `test_a_camera_id_outside_1_to_64_characters_is_refused` with 0 and 65 and each one's reason; it fails with `DID NOT RAISE`

## 4. Code (green)
- [ ] 4.1 `camera_id` with a minimum and maximum length in `events.py`

## 5. Docs
- [ ] 5.1 Regenerate `docs/contracts/schemas/camera-detection.v1.json`; the diff shows `minLength` and `maxLength`
- [ ] 5.2 The session sheet's bug table: the issue number, and the regression test's name
