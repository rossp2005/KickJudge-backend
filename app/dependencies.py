from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from .database import SessionLocal
from .models import User
from .auth import decode_token


JUDGES = ["judge1", "judge2", "judge3"]

security = HTTPBearer(auto_error=False)


# open and close database session
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# get logged in user
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    if credentials is None:
        raise HTTPException(status_code=401, detail="Login required")

    username = decode_token(credentials.credentials)

    if username is None:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.username == username).first()

    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    return user


# check user is admin
def require_admin(user: User = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin required")

    return user


# check user is judge
def require_judge(user: User = Depends(get_current_user)):
    if user.role != "judge" or user.username not in JUDGES:
        raise HTTPException(status_code=403, detail="Judge required")

    return user
