import jwt

from os import environ
from datetime import datetime, timedelta, timezone
from pwdlib import PasswordHash


# password hashing setup
password_hash = PasswordHash.recommended()


# token settings
SECRET_KEY = environ["SECRET_KEY"]
ALGORITHM = "HS256"


# hash password
def hash_password(password):
    return password_hash.hash(password)


# check password
def verify_password(password, hashed_password):
    return password_hash.verify(password, hashed_password)


# create login token
def create_token(username):
    expiry = datetime.now(timezone.utc) + timedelta(hours=8)

    data = {
        "sub": username,
        "exp": expiry
    }

    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)


# check login token
def decode_token(token):
    try:
        data = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={"require": ["sub", "exp"]}
        )

        return data["sub"]

    except jwt.InvalidTokenError:
        return None
