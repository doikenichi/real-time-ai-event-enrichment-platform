import asyncio
import logging
from collections.abc import Callable, Coroutine, Sequence
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from ingest_api.events import CameraDetection

logger = logging.getLogger(__name__)

ReadinessCheck = Callable[[], Coroutine[Any, Any, bool]]


def problem(status: int, title: str, **extra: Any) -> JSONResponse:
    """Creates JSONResponse for error responses"""
    return JSONResponse(
        status_code=status,
        media_type="application/problem+json",
        content={
            "type": "about:blank",
            "title": title,
            "status": status,
            **extra,
        },
    )


RESPONSE_TIMEOUT = 0.8


def create_app(readiness_checks: Sequence[ReadinessCheck]) -> FastAPI:
    """Create the ingest API with injectable dependency readiness checks."""
    app = FastAPI(title="Ingest API")

    @app.get("/livez")
    async def livez() -> JSONResponse:
        """Report that the process is alive without checking dependencies."""
        return JSONResponse(
            status_code=200,
            media_type="application/json",
            content={"status": "alive"},
        )

    @app.get("/readyz")
    async def readyz() -> JSONResponse:
        """Report whether all configured readiness checks pass."""
        try:
            async with asyncio.timeout(
                RESPONSE_TIMEOUT
            ):  # 1. one time budget for everything
                async with asyncio.TaskGroup() as group:  # 2. start every check at once
                    tasks = [group.create_task(check()) for check in readiness_checks]

            if all(task.result() for task in tasks):  # 4. every check answered True
                return JSONResponse(
                    status_code=200,
                    media_type="application/json",
                    content={
                        "type": "about:blank",
                        "title": "success",
                        "status": 200,
                    },
                )
            return problem(503, "Service Unavailable")
        except (TimeoutError, ExceptionGroup):  # 3. too slow, or a check crashed
            return problem(503, "Service Unavailable")

    @app.post("/events", status_code=202)
    async def event_create(event: CameraDetection) -> JSONResponse:
        """Create an event."""
        return JSONResponse(
            status_code=202,
            media_type="application/json",
            content={"event_id ": "123"},
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        field_errors: list[str] = [str(error["loc"][-1]) for error in exc.errors()]
        if field_errors:
            logger.warning("detection_rejected", extra={"refused_fields": field_errors})
        return problem(
            422,
            "Unprocessable Content",
            errors=[
                {
                    "pointer": "#/" + "/".join(str(part) for part in error["loc"][1:]),
                    "reason": error["type"],
                }
                for error in exc.errors()
            ],
        )

    return app
