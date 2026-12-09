from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app, get_db
from app.database import Base
from app.models import User
from app.auth import create_token


# create separate database for testing
engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(bind=engine)

Base.metadata.create_all(bind=engine)


# use test database instead of main database
def override_get_db():
    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


# create test accounts
db = TestingSessionLocal()

admin = User(
    username="test_admin",
    password_hash="unused",
    role="admin"
)

judge = User(
    username="test_judge",
    password_hash="unused",
    role="judge"
)

db.add(admin)
db.add(judge)
db.commit()
db.close()


# authenticate admin requests
client = TestClient(app)

client.headers.update({
    "Authorization": f"Bearer {create_token('test_admin')}"
})


# test backend is running
def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# test invalid fighter name
def test_invalid_fighter():
    response = client.post("/fighters", json={
        "name": "",
        "country": "Ireland",
        "weight_class": "-75kg"
    })

    assert response.status_code == 422


# test missing fighter details
def test_missing_details():
    response = client.post("/fighters", json={
        "name": "Test Fighter"
    })

    assert response.status_code == 422


# test adding a fighter
def test_create_fighter():
    response = client.post("/fighters", json={
        "name": "Test Fighter",
        "country": "Ireland",
        "weight_class": "-75kg"
    })

    assert response.status_code == 201
    assert response.json()["name"] == "Test Fighter"


# test getting all fighters
def test_get_fighters():
    response = client.get("/fighters")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# test getting fighter by id
def test_get_fighter():
    response = client.post("/fighters", json={
        "name": "Test Fighter",
        "country": "Ireland",
        "weight_class": "-75kg"
    })

    fighter_id = response.json()["id"]

    response = client.get(f"/fighters/{fighter_id}")

    assert response.status_code == 200
    assert response.json()["id"] == fighter_id


# test updating fighter
def test_update_fighter():
    response = client.post("/fighters", json={
        "name": "Test Fighter",
        "country": "Ireland",
        "weight_class": "-75kg"
    })

    fighter_id = response.json()["id"]

    response = client.put(f"/fighters/{fighter_id}", json={
        "name": "Updated Fighter",
        "country": "Ireland",
        "weight_class": "-80kg"
    })

    assert response.status_code == 200
    assert response.json()["weight_class"] == "-80kg"


# test deleting fighter
def test_delete_fighter():
    response = client.post("/fighters", json={
        "name": "Test Fighter",
        "country": "Ireland",
        "weight_class": "-75kg"
    })

    fighter_id = response.json()["id"]

    response = client.delete(f"/fighters/{fighter_id}")

    assert response.status_code == 200

    response = client.get(f"/fighters/{fighter_id}")

    assert response.status_code == 404


# test fighter that does not exist
def test_fighter_not_found():
    response = client.get("/fighters/999999")

    assert response.status_code == 404


# test request without login
def test_unauthorised_fighter():
    with TestClient(app) as public_client:
        response = public_client.post("/fighters", json={
            "name": "Test Fighter",
            "country": "Ireland",
            "weight_class": "-75kg"
        })

    assert response.status_code == 401


# test judge cannot create fighter
def test_judge_permissions():
    with TestClient(app) as judge_client:
        response = judge_client.post(
            "/fighters",
            headers={
                "Authorization": f"Bearer {create_token('test_judge')}"
            },
            json={
                "name": "Test Fighter",
                "country": "Ireland",
                "weight_class": "-75kg"
            }
        )

    assert response.status_code == 403
