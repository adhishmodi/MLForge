"""Shared pytest fixtures."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from mlforge.main import create_app


@pytest.fixture
def client() -> Iterator[TestClient]:
    """Return an isolated API client with application lifespan enabled."""
    with TestClient(create_app()) as test_client:
        yield test_client
