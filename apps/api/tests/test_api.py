"""API smoke tests using TestClient (no external DB required for unit tests)."""
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    with patch("app.database.engine"), patch("app.database.SessionLocal"):
        from app.main import app
        return TestClient(app)


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Supply Chain" in response.json()["message"]


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_openapi_docs(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    data = response.json()
    assert "paths" in data
    assert "/api/auth/login" in data["paths"]


def test_login_wrong_credentials(client):
    with patch("app.routers.auth.get_db") as mock_db:
        mock_session = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = None
        mock_db.return_value = iter([mock_session])
        response = client.post(
            "/api/auth/login",
            data={"username": "wrong", "password": "wrong"},
        )
    assert response.status_code == 401


def test_protected_endpoint_requires_auth(client):
    response = client.get("/api/inventory/items")
    assert response.status_code == 401
