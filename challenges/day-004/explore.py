"""Day 004 exploratory session helper: talk to ingest-api from a Python prompt.

No server needed: requests go straight into the app, in the same process.
(A real server arrives with the Docker milestone; then the same session works with curl.)

Start it (from the repo root):
    uv run --package ingest-api python -i challenges/day-004/explore.py

Then, at the >>> prompt:
    send(VALID)                                  # the back-door detection from J2
    send({**VALID, "label": "cat"})              # vary ONE thing at a time
    send_raw('{"event_id": ')                    # a body that isn't valid JSON
    send_raw("hello", content_type="text/plain")  # the wrong content type
    get("/readyz")                               # the probes
    VALID                                        # look at the starting point again

Log records (WARNING and above) print as lines starting with "LOG".
A Python traceback after a send means the app crashed: that's a 500. Write it down!
Leave with exit() or Ctrl+D.
"""

import asyncio
import json
import logging
from typing import Any

import httpx
from ingest_api.app import create_app

# The back-door camera's detection from journey J2 (02:14:05 Alberta time, UTC-6).
VALID: dict[str, Any] = {
    "event_id": "6f1c2a4e-8b0d-4a51-9d3e-2c7f0e9b1a42",
    "camera_id": "back-door",
    "label": "person",
    "confidence": 0.91,
    "observed_at": "2026-11-30T02:14:05-06:00",
}

# The attributes every log record has; anything else was passed with `extra=`.
_STANDARD = set(vars(logging.makeLogRecord({}))) | {"message", "asctime"}


class _ShowExtras(logging.Formatter):
    """Print a log record with its extra fields, so you can see what a log would store."""

    def format(self, record: logging.LogRecord) -> str:
        extras = {k: v for k, v in vars(record).items() if k not in _STANDARD}
        return f"LOG {record.levelname} {record.name}: {record.getMessage()} {extras}"


_handler = logging.StreamHandler()
_handler.setFormatter(_ShowExtras())
logging.basicConfig(level=logging.WARNING, handlers=[_handler])

APP = create_app(readiness_checks=[])


async def _request(method: str, path: str, **kwargs: Any) -> httpx.Response:
    transport = httpx.ASGITransport(app=APP)
    async with httpx.AsyncClient(transport=transport, base_url="http://ingest") as http:
        return await http.request(method, path, **kwargs)


def _show(response: httpx.Response) -> None:
    print(response.status_code, response.headers.get("content-type"))
    try:
        print(json.dumps(response.json(), indent=2))
    except ValueError:
        print(repr(response.text))


def send(body: Any) -> None:
    """POST any Python value to /events as JSON (a dict, a list, a number, None...)."""
    _show(asyncio.run(_request("POST", "/events", json=body)))


def send_raw(content: str | bytes, content_type: str = "application/json") -> None:
    """POST raw text or bytes to /events, with the content type you choose."""
    headers = {"content-type": content_type}
    _show(asyncio.run(_request("POST", "/events", content=content, headers=headers)))


def get(path: str) -> None:
    """GET any path, for example /livez, /readyz, /docs or /openapi.json."""
    _show(asyncio.run(_request("GET", path)))


print("ingest-api explorer ready. Try: send(VALID)   (help: print(__doc__))")
