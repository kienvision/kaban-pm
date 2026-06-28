import pytest
from fastapi import Depends, FastAPI, Request
from fastapi.testclient import TestClient
from starlette.middleware.sessions import SessionMiddleware

from app.auth import require_user
from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_me_is_null_when_logged_out(client):
    assert client.get("/api/me").json() == {"user": None}


def test_login_success_then_me(client):
    response = client.post(
        "/api/login", json={"username": "user", "password": "password"}
    )
    assert response.status_code == 200
    assert response.json() == {"user": "user"}
    assert client.get("/api/me").json() == {"user": "user"}


def test_login_failure(client):
    response = client.post(
        "/api/login", json={"username": "user", "password": "wrong"}
    )
    assert response.status_code == 401
    assert client.get("/api/me").json() == {"user": None}


def test_logout_clears_session(client):
    client.post("/api/login", json={"username": "user", "password": "password"})
    assert client.get("/api/me").json() == {"user": "user"}
    client.post("/api/logout")
    assert client.get("/api/me").json() == {"user": None}


def _protected_app() -> FastAPI:
    protected = FastAPI()
    protected.add_middleware(SessionMiddleware, secret_key="test")

    @protected.post("/login")
    def login(request: Request):
        request.session["user"] = "user"
        return {"ok": True}

    @protected.get("/protected")
    def protected_route(user: str = Depends(require_user)):
        return {"user": user}

    return protected


def test_require_user_blocks_unauthenticated():
    client = TestClient(_protected_app())
    assert client.get("/protected").status_code == 401


def test_require_user_allows_authenticated():
    client = TestClient(_protected_app())
    client.post("/login")
    response = client.get("/protected")
    assert response.status_code == 200
    assert response.json() == {"user": "user"}
