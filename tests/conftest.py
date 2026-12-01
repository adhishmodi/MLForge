"""Shared pytest fixtures."""

import pytest
from fastapi.testclient import TestClient

from mlforge.main import create_app


@pytest.fixture
def client() -> TestClient:
    """Return an isolated in-process API client."""
    return TestClient(create_app())
