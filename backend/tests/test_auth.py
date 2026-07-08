from fastapi.testclient import TestClient

from app.main import app


def test_me_requires_auth():
    client = TestClient(app)
    response = client.get("/api/me")
    assert response.status_code == 401


def test_login_success_sets_session():
    client = TestClient(app)
    response = client.post(
        "/api/login", json={"username": "user", "password": "password"}
    )
    assert response.status_code == 200
    assert response.json() == {"user": "user"}
    # Session cookie now grants access to the protected route.
    me = client.get("/api/me")
    assert me.status_code == 200
    assert me.json() == {"user": "user"}


def test_login_invalid_credentials():
    client = TestClient(app)
    response = client.post(
        "/api/login", json={"username": "user", "password": "wrong"}
    )
    assert response.status_code == 401
    assert client.get("/api/me").status_code == 401


def test_logout_clears_session():
    client = TestClient(app)
    client.post("/api/login", json={"username": "user", "password": "password"})
    assert client.get("/api/me").status_code == 200
    client.post("/api/logout")
    assert client.get("/api/me").status_code == 401
