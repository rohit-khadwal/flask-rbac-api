import pytest
from app import create_app
from app.extensions import db as _db


@pytest.fixture
def app():
    app = create_app("config.TestingConfig")
    with app.app_context():
        _db.create_all()
        yield app
        _db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_register(client):
    res = client.post("/api/auth/register", json={
        "username": "alice", "email": "alice@example.com", "password": "secret"
    })
    assert res.status_code == 201
    assert res.get_json()["user"]["username"] == "alice"


def test_register_duplicate(client):
    payload = {"username": "bob", "email": "bob@example.com", "password": "pass"}
    client.post("/api/auth/register", json=payload)
    res = client.post("/api/auth/register", json=payload)
    assert res.status_code == 409


def test_login_success(client):
    client.post("/api/auth/register", json={
        "username": "carol", "email": "carol@example.com", "password": "pass123"
    })
    res = client.post("/api/auth/login", json={"username": "carol", "password": "pass123"})
    assert res.status_code == 200
    assert "access_token" in res.get_json()


def test_login_bad_credentials(client):
    res = client.post("/api/auth/login", json={"username": "nobody", "password": "wrong"})
    assert res.status_code == 401
