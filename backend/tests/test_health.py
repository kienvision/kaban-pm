from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_root_serves_html():
    # Serves the placeholder or the built frontend export, depending on what is
    # present; content is asserted in test_frontend.py.
    response = client.get("/")
    assert response.status_code == 200
    assert "<html" in response.text.lower()
