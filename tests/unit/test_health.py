"""Health endpoint contract tests."""

from fastapi.testclient import TestClient


def test_liveness_endpoint(client: TestClient) -> None:
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_versioned_readiness_endpoint(client: TestClient) -> None:
    response = client.get("/api/v1/readyz")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"
    assert response.json()["checks"]["application"] == "ready"


def test_request_id_is_returned(client: TestClient) -> None:
    response = client.get("/healthz", headers={"X-Request-ID": "codespaces-check_01"})

    assert response.headers["X-Request-ID"] == "codespaces-check_01"


def test_unsafe_request_id_is_replaced(client: TestClient) -> None:
    response = client.get("/healthz", headers={"X-Request-ID": "bad\r\nvalue"})

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] != "bad\r\nvalue"
    assert len(response.headers["X-Request-ID"]) == 36
