"""FastAPI application factory and HTTP middleware."""

import logging
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.responses import Response

from mlforge import __version__
from mlforge.api.routes.health import router as health_router
from mlforge.config import get_settings
from mlforge.infrastructure.auth.jwt import SupabaseJWTVerifier
from mlforge.infrastructure.database.session import create_session_factory, dispose_engine
from mlforge.observability import (
    REQUEST_ID_HEADER,
    configure_logging,
    normalize_request_id,
    request_id_context,
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Initialize process-level services; external connections are added later."""
    settings = get_settings()
    app.state.settings = settings
    configure_logging(settings.log_level)
    app.state.session_factory = create_session_factory()
    app.state.jwt_verifier = (
        SupabaseJWTVerifier(settings)
        if settings.supabase_jwks_url and settings.supabase_issuer
        else None
    )
    logger.info("MLForge API starting", extra={"app_env": settings.app_env})
    try:
        yield
    finally:
        verifier = app.state.jwt_verifier
        if verifier is not None:
            await verifier.close()
        await dispose_engine(app.state.session_factory)
        logger.info("MLForge API stopping")


def create_app() -> FastAPI:
    """Build the API using the canonical settings and route prefix."""
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        docs_url=None if settings.is_production else "/docs",
        redoc_url=None if settings.is_production else "/redoc",
        openapi_url=None if settings.is_production else "/openapi.json",
        lifespan=lifespan,
    )

    @app.middleware("http")
    async def request_context(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        request_id = normalize_request_id(request.headers.get(REQUEST_ID_HEADER))
        token = request_id_context.set(request_id)
        try:
            response = await call_next(request)
            response.headers[REQUEST_ID_HEADER] = request_id
            return response
        finally:
            request_id_context.reset(token)

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": "http_error",
                    "message": str(exc.detail),
                    "request_id": request_id_context.get(),
                }
            },
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
        details = [
            {"location": list(error["loc"]), "type": error["type"]} for error in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "validation_error",
                    "message": "Request validation failed.",
                    "details": details,
                    "request_id": request_id_context.get(),
                }
            },
        )

    @app.exception_handler(Exception)
    async def unexpected_error(_: Request, exc: Exception) -> JSONResponse:
        logger.error(
            "Unhandled application error",
            exc_info=(type(exc), exc, exc.__traceback__),
        )
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "internal_error",
                    "message": "An unexpected error occurred.",
                    "request_id": request_id_context.get(),
                }
            },
        )

    app.include_router(health_router, prefix=settings.api_v1_prefix)
    app.include_router(health_router)
    return app


app = create_app()
