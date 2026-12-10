# Session: POST /events with hostile input (day 004, 2026-12-03)
**Charter:** Explore `POST /events` in `ingest-api` with malformed, wrong-type and hostile detections (the Antisocial tour) to discover what a camera developer sees when a detection is refused, and whether any refused value, or anything else, leaks into the answer or the logs
**Tour:** Antisocial (EST ch. 4, the seedy district) · **Persona:** Dev, writing the camera simulator, and reading every answer in a terminal · **Time box:** 15 min (12 explore + 3 debrief)
**Build / commit:** <run `git rev-parse --short HEAD`> · **Environment:** `uv run --package ingest-api python -i challenges/day-004/explore.py` (in-process, no server)

## Notes (as you go)
<!-- One line per try: what you sent, what you saw, and a question if one came up. Example of the format (a different app):
- 19:02 tried a quantity of -1 in the cart → 422, pointer #/quantity, reason greater_than_equal. Question: is 0 allowed?
-->
- blank shows missing and no actual error
- long string is not validated
- invalid json is informed, as long as partially json is informed

## Bugs
| # | Summary | Severity | Issue | Regression scenario |
|---|---|---|---|---|
| | | | | |

## Debrief (PROOF)
- **Past:** what happened
- **Results:** what was found
- **Obstacles:** what got in the way
- **Outlook:** what's left; new charters
- **Feelings:** confidence in this area (1–5) and why
- **Time split:** design and execution NN% · bug investigation NN% · setup NN%
