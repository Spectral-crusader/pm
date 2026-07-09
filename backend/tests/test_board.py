import pytest
from fastapi.testclient import TestClient

from app import db
from app.main import app

SAMPLE_BOARD = {
    "columns": [{"id": "c1", "title": "A", "cardIds": ["k1"]}],
    "cards": {"k1": {"id": "k1", "title": "Task", "details": "Do it"}},
}


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    monkeypatch.setenv("DATABASE_PATH", str(path))
    db.init_db()
    return path


@pytest.fixture
def client(db_path):
    return TestClient(app)


def login(client):
    client.post("/api/login", json={"username": "user", "password": "password"})


def test_board_requires_auth(client):
    assert client.get("/api/board").status_code == 401
    assert client.put("/api/board", json=SAMPLE_BOARD).status_code == 401


def test_db_created_on_first_use(client, db_path):
    login(client)
    client.get("/api/board")
    assert db_path.exists()


def test_get_returns_seeded_board(client):
    login(client)
    response = client.get("/api/board")
    assert response.status_code == 200
    board = response.json()
    assert len(board["columns"]) == 5
    assert "card-1" in board["cards"]


def test_put_persists_board(client):
    login(client)
    put = client.put("/api/board", json=SAMPLE_BOARD)
    assert put.status_code == 200
    assert client.get("/api/board").json() == SAMPLE_BOARD


def test_put_rejects_invalid_board(client):
    login(client)
    assert client.put("/api/board", json={"columns": "nope"}).status_code == 422
    assert client.put("/api/board", json={}).status_code == 422
