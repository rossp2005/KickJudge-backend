import jwt

from app.auth import hash_password, verify_password
from app.auth import create_token, SECRET_KEY, ALGORITHM


# test password is hashed
def test_password_hash():
    password = "TestPassword123"
    hashed = hash_password(password)

    assert hashed != password


# test correct password
def test_correct_password():
    hashed = hash_password("TestPassword123")

    assert verify_password("TestPassword123", hashed)


# test incorrect password
def test_wrong_password():
    hashed = hash_password("TestPassword123")

    assert not verify_password("WrongPassword", hashed)


# test login token
def test_create_token():
    token = create_token("judge1")

    data = jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM]
    )

    assert data["sub"] == "judge1"
    assert "exp" in data
