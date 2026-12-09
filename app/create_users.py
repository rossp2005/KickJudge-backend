from getpass import getpass

from .database import SessionLocal, engine, Base
from .models import User
from .auth import hash_password


# create tables
Base.metadata.create_all(bind=engine)


# create initial accounts
def create_users():
    db = SessionLocal()

    accounts = {
        "admin": "admin",
        "judge1": "judge",
        "judge2": "judge",
        "judge3": "judge"
    }

    try:
        for username, role in accounts.items():
            existing = db.query(User).filter(
                User.username == username
            ).first()

            if existing:
                continue

            password = getpass(f"Enter password for {username}: ")

            while len(password) < 8:
                password = getpass("Enter at least 8 characters: ")

            user = User(
                username=username,
                password_hash=hash_password(password),
                role=role
            )

            db.add(user)
            db.commit()

            print(f"{username} created")

    finally:
        db.close()


if __name__ == "__main__":
    create_users()
