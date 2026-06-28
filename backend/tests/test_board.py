import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Each test gets an isolated, fresh SQLite database.
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    return TestClient(app)


@pytest.fixture
def auth_client(client):
    client.post("/api/login", json={"username": "user", "password": "password"})
    return client


def test_get_board_seeds_default(auth_client):
    response = auth_client.get("/api/board")
    assert response.status_code == 200
    board = response.json()
    assert len(board["columns"]) == 5
    assert board["columns"][0]["id"] == "col-backlog"
    assert "card-1" in board["cards"]


def test_db_file_created_on_first_read(auth_client, tmp_path):
    assert not (tmp_path / "test.db").exists()
    auth_client.get("/api/board")
    assert (tmp_path / "test.db").exists()


def test_put_then_get_roundtrip(auth_client):
    board = auth_client.get("/api/board").json()
    board["columns"][0]["title"] = "Renamed"
    board["cards"]["card-1"]["title"] = "Edited card"

    put = auth_client.put("/api/board", json=board)
    assert put.status_code == 200

    fetched = auth_client.get("/api/board").json()
    assert fetched["columns"][0]["title"] == "Renamed"
    assert fetched["cards"]["card-1"]["title"] == "Edited card"


def test_put_rejects_malformed_payload(auth_client):
    response = auth_client.put("/api/board", json={"columns": "not-a-list"})
    assert response.status_code == 422


def test_board_requires_auth(client):
    assert client.get("/api/board").status_code == 401
    assert client.put("/api/board", json={"columns": [], "cards": {}}).status_code == 401
