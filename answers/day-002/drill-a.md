# Answer sheet: Day 002, drill A (liveness regression test)

> Verified? The test logic was reviewed, but not run here (FastAPI isn't installable in the mentor's sandbox). Run `lab test a liveness` to confirm: red before the fix, green after.

## The answer
The new test, in `services/ingest-api/tests/test_health.py`:
```python
@pytest.mark.asyncio
async def test_liveness_never_runs_readiness_checks() -> None:
    calls: list[str] = []

    async def spy() -> bool:
        calls.append("called")
        return True

    async with client_for(spy) as client:
        response = await client.get("/livez")

    assert response.status_code == 200
    assert calls == []
```
The fix, in `app.py`:
```python
    @app.get("/livez")
    async def livez() -> dict[str, str]:
        """Liveness: the process is up. Never checks dependencies."""
        return {"status": "alive"}
```
The spec's liveness scenario gets `- **AND** no readiness check is run`. The hang scenario says one budget everywhere, for example: *GIVEN a readiness check never answers, WHEN an orchestrator calls `GET /readyz`, THEN the service responds `503` with problem details within 1 second.*

## Line by line
- `calls: list[str] = []`: the spy's notebook. It's created fresh in each test, so tests don't share state.
- `async def spy()`: it has the same shape as any readiness check (no arguments, awaitable, returns a `bool`), so `create_app` accepts it. That's the port at work.
- `calls.append("called")`: the only thing that makes it a spy rather than a fake.
- `assert calls == []`: the assertion on the **rule** ("never run a check"), not only on the symptom (a 200).
- The fix returns a constant. Liveness answers "the process is running", and nothing else.

## Why this way
| Choice | Alternative | Trade-off |
|---|---|---|
| a hand-written spy | `unittest.mock.AsyncMock` and `assert_not_awaited()` | `AsyncMock` is shorter, and common in industry code. A hand-written spy shows the idea with no magic. Use `AsyncMock` once the idea is routine. |
| a separate regression test | changing the old test | a separate test is named after the bug. Its name in the suite says what must never happen again. |

## Common mistakes
- Asserting on `response.json()` (`{"ready": ...}`): that tests the body, not whether checks ran.
- Creating `calls` outside the test (at module level): tests then share it, and the result depends on their order.
- Writing the fix first: you lose the red commit, which is the evidence that the test can catch the bug.

## Check yourself
1. Which wrong implementation of `/livez` would still pass yesterday's liveness test, but fail today's?
2. Why is a restart storm worse than a pod that's simply not ready?
3. What's the difference between a fake, a stub and a spy?
