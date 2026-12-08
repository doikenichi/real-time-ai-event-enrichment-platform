# Accept every detection label

> Day 004, drill A. A bug fix from the Day 003 review: the spec was right, the code wasn't, and no test noticed.

## Why
The `event-schema` spec says a camera detection's `label` is `person`, `vehicle`, `animal` or `package`. The model (`services/ingest-api/src/ingest_api/events.py`) lists `ready`, `unavailable`, `unknown` and `person` instead: the dashboard's service states, copied by mistake. So in journey J2, a car in Maya's driveway (`vehicle`) or a parcel at the door (`package`) is refused with `422`, and `"ready"` is accepted as something a camera saw.

The tests stayed green because they only checked words that must be **refused**. A rule with a short list of allowed values needs a test on **both** sides: every allowed value is accepted, and unknown values are refused (equivalence partitioning).

## What changes
- A new scenario: every label in the spec is accepted (one parametrized test, one case per label)
- `CameraDetection.label` lists exactly the four labels from the spec
- The published contract `docs/contracts/schemas/camera-detection.v1.json` is regenerated, so its `enum` matches

## Out of scope
- New labels (for example `bicycle`): a schema change for a later wave, with a compatibility check (DDIA ch. 5)

## Impact
- Capability: `event-schema`
- Code: `services/ingest-api/src/ingest_api/events.py`; tests: `services/ingest-api/tests/test_events.py`
- Contract: `docs/contracts/schemas/camera-detection.v1.json` (a fix: v1 was meant to have these four labels from the start)
