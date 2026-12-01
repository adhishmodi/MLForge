"""Process-level liveness and dependency-aware readiness endpoints."""

from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter(tags=["health"])


@router.get("/healthz", summary="Liveness probe")
async def health() -> dict[str, str]:
    """Report that the API process can respond to requests."""
    return {"status": "ok"}


@router.get("/readyz", summary="Dependency readiness", response_model=None)
async def readiness(request: Request) -> dict[str, Any] | JSONResponse:
    """Check PostgreSQL connectivity without exposing connection details."""
    factory = getattr(request.app.state, "session_factory", None)
    if factory is None:
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "checks": {"database": "not_configured"}},
        )
    try:
        async with factory() as session:
            await session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "checks": {"database": "unavailable"}},
        )
    return {"status": "ready", "checks": {"database": "ready"}}
