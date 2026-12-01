"""Fail-closed Supabase JWT verification using the project's JWKS."""

import asyncio
import time
from typing import Any

import httpx
import jwt
from fastapi import HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError

from mlforge.config import Settings

ALLOWED_ALGORITHMS = {"ES256", "RS256", "EdDSA"}
bearer_scheme = HTTPBearer(auto_error=False)


class SupabaseJWTVerifier:
    """Verify asymmetric Supabase access tokens and enforce the single-owner policy."""

    def __init__(
        self,
        settings: Settings,
        *,
        client: httpx.AsyncClient | None = None,
        cache_seconds: int = 300,
    ) -> None:
        if not settings.supabase_jwks_url or not settings.supabase_issuer:
            raise ValueError("Supabase JWKS URL and issuer are required.")
        self.settings = settings
        self.client = client or httpx.AsyncClient(timeout=httpx.Timeout(5.0))
        self._owns_client = client is None
        self.cache_seconds = cache_seconds
        self._keys: dict[str, dict[str, Any]] = {}
        self._expires_at = 0.0
        self._lock = asyncio.Lock()

    async def close(self) -> None:
        if self._owns_client:
            await self.client.aclose()

    async def _load_keys(self) -> dict[str, dict[str, Any]]:
        now = time.monotonic()
        if self._keys and now < self._expires_at:
            return self._keys
        async with self._lock:
            if self._keys and time.monotonic() < self._expires_at:
                return self._keys
            response = await self.client.get(self.settings.supabase_jwks_url or "")
            response.raise_for_status()
            payload = response.json()
            keys = payload.get("keys")
            if not isinstance(keys, list) or not keys:
                raise ValueError("JWKS response does not contain signing keys.")
            indexed = {
                str(item["kid"]): item
                for item in keys
                if isinstance(item, dict) and item.get("kid") and item.get("use", "sig") == "sig"
            }
            if not indexed:
                raise ValueError("JWKS response contains no usable signing keys.")
            self._keys = indexed
            self._expires_at = time.monotonic() + self.cache_seconds
            return self._keys

    async def verify(self, token: str) -> str:
        """Return the verified subject; never return or log the raw bearer token."""
        try:
            header = jwt.get_unverified_header(token)
            algorithm = header.get("alg")
            key_id = header.get("kid")
            if algorithm not in ALLOWED_ALGORITHMS or not isinstance(key_id, str):
                raise InvalidTokenError("Unsupported token header.")
            jwk = (await self._load_keys()).get(key_id)
            if jwk is None:
                self._expires_at = 0
                jwk = (await self._load_keys()).get(key_id)
            if jwk is None:
                raise InvalidTokenError("Unknown signing key.")
            signing_key = jwt.PyJWK.from_dict(jwk, algorithm=algorithm).key
            claims = jwt.decode(
                token,
                signing_key,
                algorithms=[algorithm],
                audience=self.settings.supabase_audience,
                issuer=self.settings.supabase_issuer,
                options={"require": ["exp", "iss", "aud", "sub"]},
            )
            subject = claims.get("sub")
            if not isinstance(subject, str) or not subject:
                raise InvalidTokenError("Missing subject.")
            return subject
        except (InvalidTokenError, ValueError, KeyError, TypeError, httpx.HTTPError) as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired bearer token.",
                headers={"WWW-Authenticate": "Bearer"},
            ) from exc


async def get_current_owner(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = __import__(
        "fastapi").Depends(bearer_scheme),
) -> str:
    """Authenticate a bearer token and enforce the configured owner subject."""
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Bearer authentication is required.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    verifier: SupabaseJWTVerifier | None = getattr(request.app.state, "jwt_verifier", None)
    if verifier is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Authentication is not configured.",
        )
    subject = await verifier.verify(credentials.credentials)
    owner_subject = request.app.state.settings.owner_subject
    if not owner_subject:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Owner authorization is not configured.",
        )
    if subject != owner_subject:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden.")
    return subject
