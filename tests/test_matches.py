import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app, get_db
from app.database import Base
from app.models import User, Fighter
from app.auth import create_token


# test database
@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)

    db = Session()

    for name in ["admin", "judge1", "judge2", "judge3"]:
        role = "admin" if name == "admin" else "judge"
        db.add(User(username=name, password_hash="unused", role=role))

    for name in ["Red Fighter", "Blue Fighter"]:
        db.add(Fighter(name=name, country="Ireland", weight_class="-75kg"))

    db.commit()
    db.close()

    def override_get_db():
        db = Session()
        try:
            yield db
        finally:
            db.close()

    previous = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = override_get_db

    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous)
        engine.dispose()


# login headers
def headers(username):
    return {"Authorization": f"Bearer {create_token(username)}"}


# create and start match
def start_match(client):
    response = client.post("/matches", headers=headers("admin"), json={
        "red_fighter_id": 1,
        "blue_fighter_id": 2,
        "rounds": 3
    })

    assert response.status_code == 201
    match_id = response.json()["id"]

    response = client.post(
        f"/matches/{match_id}/start", headers=headers("admin")
    )

    assert response.status_code == 200
    return match_id


# test active match
def test_start_match(client):
    match_id = start_match(client)
    response = client.get("/matches/active")

    assert response.status_code == 200
    assert response.json()["id"] == match_id
    assert response.json()["status"] == "active"


# test scoring and undo
def test_scoring(client):
    match_id = start_match(client)
    judge = headers("judge1")
    url = f"/matches/{match_id}/scores"

    response = client.post(url, headers=judge, json={
        "corner": "red",
        "points": 2,
        "round_number": 1
    })

    assert response.status_code == 201
    assert response.json()["points"] == 2

    response = client.delete(url + "/undo", headers=judge)
    assert response.status_code == 200

    response = client.get(f"/matches/{match_id}/my-scores", headers=judge)
    assert response.json() == []
