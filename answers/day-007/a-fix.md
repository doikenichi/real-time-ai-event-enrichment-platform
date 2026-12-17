# Answer sheet: Day 007, A-fix (the contract names the right schema)

> Verified? **Yes**, on 2026-12-16, with Python 3.15 (beta 4) and Node.js 26.15: run red and green against the repo, with the results the guide gives.

## The answer
In `docs/contracts/openapi.yaml`, under `/events` → `post` → `responses`:
```yaml
        "202":
          description: the detection was accepted for processing
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/EventAccepted"
        "422":
          description: validation failed; one or more fields are missing or invalid
          content:
            application/problem+json:
              schema:
                $ref: "#/components/schemas/ValidationProblem"
```

## Line by line
- `content` lists the body for each media type the answer can have. No `content` means "no body described".
- `application/json` for the success, `application/problem+json` for the error: that's what the service really sends (RFC 9457 for problems).
- `$ref` points to a schema defined once, under `components`.

## Why this way
- The test reads the contract only. `test_events_api.py` already proves what the service answers. Together they pin both sides.
- **Alternatives:** generate the file from FastAPI and fail when the committed copy differs (a *snapshot* or *diff check*), or let a tool such as Schemathesis call the running service from the contract. Both check more and need more setup. The second one suits the CI phase.

## Common mistakes
- `content` indented under `description`'s text instead of beside it: the YAML parses and the test still says `None`.
- Fixing `422` only: the `202` case stays red. That's why the test is parametrized, one case per answer.

## Check yourself
1. Why did every unit test pass while the contract was wrong?
2. What would a client generator have produced from the wrong file?
