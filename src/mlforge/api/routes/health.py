"""Process-level health and readiness endpoints."""

from typing import Any

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/healthz", summary="Liveness probe")
async def health() -> dict[str, str]:
    """Report that the API process can respond to requests."""
    return {"status": "ok"}


@router.get("/readyz", summary="Readiness probe")
async def readiness() -> dict[str, Any]:
    """Report foundation readiness; dependency checks arrive with DB integration."""
    return {
        "status": "ready",
        "checks": {"application": "ready"},
        "note": "Database and external dependency checks are not configured yet.",
    }
