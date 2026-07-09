import pytest
from fastapi.testclient import TestClient

from app import ai, db
from app.main import app
from app.schemas import ChatResponse, Operation


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "test.db"))
    db.init_db()
    return TestClient(app)


def login(client):
    client.post("/api/login", json={"username": "user", "password": "password"})


def fake_reply(monkeypatch, reply="ok", operations=None):
    response = ChatResponse(reply=reply, operations=operations or [])
    monkeypatch.setattr(ai, "chat", lambda board, history, message: response)


def get_board(client):
    return client.get("/api/board").json()


def test_chat_requires_auth(client):
    assert client.post("/api/chat", json={"message": "hi"}).status_code == 401


def test_chat_adds_card(client, monkeypatch):
    fake_reply(
        monkeypatch,
        reply="Added it.",
        operations=[Operation(op="create", column_id="col-backlog", title="Write docs")],
    )
    login(client)
    response = client.post("/api/chat", json={"message": "add a card"})
    body = response.json()
    assert body["board_updated"] is True
    assert body["reply"] == "Added it."
    titles = [c["title"] for c in body["board"]["cards"].values()]
    assert "Write docs" in titles
    # Persisted.
    assert "Write docs" in [c["title"] for c in get_board(client)["cards"].values()]


def test_chat_moves_card(client, monkeypatch):
    fake_reply(
        monkeypatch,
        operations=[Operation(op="move", card_id="card-1", column_id="col-done")],
    )
    login(client)
    board = client.post("/api/chat", json={"message": "move it"}).json()["board"]
    done = next(c for c in board["columns"] if c["id"] == "col-done")
    backlog = next(c for c in board["columns"] if c["id"] == "col-backlog")
    assert "card-1" in done["cardIds"]
    assert "card-1" not in backlog["cardIds"]


def test_chat_plain_question_no_update(client, monkeypatch):
    fake_reply(monkeypatch, reply="It is a Kanban board.", operations=[])
    login(client)
    before = get_board(client)
    body = client.post("/api/chat", json={"message": "what is this?"}).json()
    assert body["board_updated"] is False
    assert body["reply"] == "It is a Kanban board."
    assert body["board"] == before


def test_chat_invalid_ops_do_not_corrupt_board(client, monkeypatch):
    fake_reply(
        monkeypatch,
        operations=[
            Operation(op="move", card_id="does-not-exist", column_id="col-done"),
            Operation(op="create", column_id="no-such-column", title="Nope"),
            Operation(op="edit", card_id="ghost", title="X"),
        ],
    )
    login(client)
    before = get_board(client)
    body = client.post("/api/chat", json={"message": "break it"}).json()
    assert body["board_updated"] is False
    assert body["board"] == before


def test_chat_cannot_rename_columns(client, monkeypatch):
    fake_reply(
        monkeypatch,
        operations=[Operation(op="create", column_id="col-backlog", title="A card")],
    )
    login(client)
    before_titles = {c["id"]: c["title"] for c in get_board(client)["columns"]}
    board = client.post("/api/chat", json={"message": "add"}).json()["board"]
    after_titles = {c["id"]: c["title"] for c in board["columns"]}
    assert after_titles == before_titles


def test_chat_reports_ai_error(client, monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    login(client)
    response = client.post("/api/chat", json={"message": "hi"})
    assert response.status_code == 502
    assert "OPENROUTER_API_KEY" in response.json()["detail"]
