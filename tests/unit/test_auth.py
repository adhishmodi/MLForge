"""Supabase JWT signature and claim verification tests."""

import asyncio
import json
from datetime import UTC, datetime, timedelta
from typing import Any

from cryptography.hazmat.primitives.asymmetric import rsa
import httpx
import jwt
import pytest
from fastapi import Depends, FastAPI, HTTPException
from fastapi.testclient import TestClient

from mlforge.config import Settings
from mlforge.infrastructure.auth.jwt import SupabaseJWTVerifier, get_current_owner


def _token_and_jwks(subject: str = "owner-subject") -> tuple[str, dict[str, Any]]:
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(private_key.public_key()))
    public_jwk.update({"kid": "test-key", "use": "sig", "alg": "RS256"})
    now = datetime.now(UTC)
    token = jwt.encode(
        {
            "iss": "https://example.supabase.co/auth/v1",
            "aud": "authenticated",
            "sub": subject,
            "iat": now,
            "exp": now + timedelta(minutes=5),
        },
        private_key,
        algorithm="RS256",
        headers={"kid": "test-key"},
    )
    return token, {"keys": [public_jwk]}


def _settings() -> Settings:
    return Settings(
        _env_file=None,
        supabase_jwks_url="https://example.test/.well-known/jwks.json",
        supabase_issuer="https://example.supabase.co/auth/v1",
        supabase_audience="authenticated",
        owner_subject="owner-subject",
    )


async def _verify_and_close(verifier: SupabaseJWTVerifier, token: str) -> str:
    try:
        return await verifier.verify(token)
    finally:
        await verifier.close()


async def _assert_invalid_and_close(verifier: SupabaseJWTVerifier, token: str) -> None:
    try:
        with pytest.raises(HTTPException) as error:
            await verifier.verify(token)
        assert error.value.status_code == 401
    finally:
        await verifier.close()


def test_valid_owner_token_is_verified_without_returning_token() -> None:
    token, jwks = _token_and_jwks()
    transport = httpx.MockTransport(
        lambda _: httpx.Response(200, json=jwks)
    )
    client = httpx.AsyncClient(transport=transport)
    verifier = SupabaseJWTVerifier(_settings(), client=client)

    subject = asyncio.run(_verify_and_close(verifier, token))

    assert subject == "owner-subject"


def test_invalid_signature_is_rejected() -> None:
    token, jwks = _token_and_jwks()
    token = token[:-4] + "xxxx"
    client = httpx.AsyncClient(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=jwks))
    )
    verifier = SupabaseJWTVerifier(_settings(), client=client)

    asyncio.run(_assert_invalid_and_close(verifier, token))


def test_wrong_issuer_is_rejected() -> None:
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    public_jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(private_key.public_key()))
    public_jwk.update({"kid": "test-key", "use": "sig", "alg": "RS256"})
    now = datetime.now(UTC)
    token = jwt.encode(
        {
            "iss": "https://attacker.example/",
            "aud": "authenticated",
            "sub": "owner-subject",
            "iat": now,
            "exp": now + timedelta(minutes=5),
        },
        private_key,
        algorithm="RS256",
        headers={"kid": "test-key"},
    )
    client = httpx.AsyncClient(
        transport=httpx.MockTransport(
            lambda _: httpx.Response(200, json={"keys": [public_jwk]})
        )
    )
    verifier = SupabaseJWTVerifier(_settings(), client=client)

    asyncio.run(_assert_invalid_and_close(verifier, token))


def test_non_owner_subject_is_distinct_from_token_validation() -> None:
    token, jwks = _token_and_jwks(subject="another-user")
    client = httpx.AsyncClient(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, json=jwks))
    )
    verifier = SupabaseJWTVerifier(_settings(), client=client)

    subject = asyncio.run(_verify_and_close(verifier, token))

    assert subject != _settings().owner_subject


def test_owner_dependency_denies_a_valid_non_owner_subject() -> None:
    class FakeVerifier:
        async def verify(self, _: str) -> str:
            return "different-subject"

    app = FastAPI()
    app.state.jwt_verifier = FakeVerifier()
    app.state.settings = _settings()

    @app.get("/private")
    async def private_route(owner: str = Depends(get_current_owner)) -> dict[str, str]:
        return {"owner": owner}

    with TestClient(app) as client:
        response = client.get("/private", headers={"Authorization": "Bearer opaque-token"})

    assert response.status_code == 403
    assert response.json()["detail"] == "Forbidden."


def test_owner_dependency_requires_bearer_token() -> None:
    app = FastAPI()
    app.state.jwt_verifier = object()
    app.state.settings = _settings()

    @app.get("/private")
    async def private_route(owner: str = Depends(get_current_owner)) -> dict[str, str]:
        return {"owner": owner}

    with TestClient(app) as client:
        response = client.get("/private")

    assert response.status_code == 401
