"""Liveness and readiness endpoints. No provider calls."""

import structlog
from fastapi import APIRouter, Request, Response, status

from app.infrastructure.database import check_database

router = APIRouter(tags=["health"])
log = structlog.get_logger(__name__)


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
async def ready(request: Request, response: Response) -> dict[str, str]:
    engine = request.app.state.engine
    timeout = request.app.state.settings.ready_timeout_seconds
    if await check_database(engine, timeout):
        return {"status": "ready"}
    # Never expose DSN or exception details to the client.
    log.warning("readiness_check_failed", component="database")
    response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return {"status": "unavailable"}
