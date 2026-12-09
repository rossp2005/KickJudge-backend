from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import logging

from .database import SessionLocal, engine
from . import models
from . import schemas
from .auth import verify_password, create_token, decode_token


# create database tables
models.Base.metadata.create_all(bind=engine)


# create log file
logging.basicConfig(
    filename="server.log",
    encoding="utf-8",
    level=logging.INFO
)


# create app
app = FastAPI(title="KickJudge")


# allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=False
)


# open and close database session
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# bearer token authentication
security = HTTPBearer(auto_error=False)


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

    user = db.query(models.User).filter(
        models.User.username == username
    ).first()

    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    return user


# check user is admin
def require_admin(user: models.User = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin required")

    return user


# check user is judge
def require_judge(user: models.User = Depends(get_current_user)):
    if user.role != "judge":
        raise HTTPException(status_code=403, detail="Judge required")

    return user


# home route to check backend is running
@app.get("/")
def home():
    return {"message": "KickJudge backend is running"}


# health check route
@app.get("/health")
def health():
    return {"status": "ok"}


# user login
@app.post("/login", response_model=schemas.Token)
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):
    account = db.query(models.User).filter(
        models.User.username == user.username
    ).first()

    if account is None or not verify_password(
        user.password, account.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    token = create_token(account.username)

    return {
        "access_token": token,
        "token_type": "bearer"
    }


# get logged in user details
@app.get("/me", response_model=schemas.UserResponse)
def get_me(user: models.User = Depends(get_current_user)):
    return user


# add a new fighter
@app.post(
    "/fighters",
    response_model=schemas.FighterResponse,
    status_code=201,
    dependencies=[Depends(require_admin)]
)
def create_fighter(
    fighter: schemas.FighterCreate,
    db: Session = Depends(get_db)
):
    logging.info("CREATE FIGHTER")

    new_fighter = models.Fighter(**fighter.model_dump())

    db.add(new_fighter)
    db.commit()
    db.refresh(new_fighter)

    return new_fighter


# get all fighters
@app.get("/fighters", response_model=list[schemas.FighterResponse])
def get_fighters(db: Session = Depends(get_db)):
    logging.info("GET ALL FIGHTERS")

    return db.query(models.Fighter).all()


# get fighter by id
@app.get("/fighters/{fighter_id}", response_model=schemas.FighterResponse)
def get_fighter(fighter_id: int, db: Session = Depends(get_db)):
    logging.info("GET FIGHTER: %s", fighter_id)

    fighter = db.query(models.Fighter).filter(
        models.Fighter.id == fighter_id
    ).first()

    if fighter is None:
        logging.error("Fighter %s not found", fighter_id)
        raise HTTPException(status_code=404, detail="Fighter not found")

    return fighter


# update fighter details
@app.put(
    "/fighters/{fighter_id}",
    response_model=schemas.FighterResponse,
    dependencies=[Depends(require_admin)]
)
def update_fighter(
    fighter_id: int,
    updated_fighter: schemas.FighterUpdate,
    db: Session = Depends(get_db)
):
    logging.info("UPDATE FIGHTER: %s", fighter_id)

    fighter = db.query(models.Fighter).filter(
        models.Fighter.id == fighter_id
    ).first()

    if fighter is None:
        logging.error("Fighter %s not found", fighter_id)
        raise HTTPException(status_code=404, detail="Fighter not found")

    for field, value in updated_fighter.model_dump().items():
        setattr(fighter, field, value)

    db.commit()
    db.refresh(fighter)

    return fighter


# delete fighter
@app.delete(
    "/fighters/{fighter_id}",
    dependencies=[Depends(require_admin)]
)
def delete_fighter(fighter_id: int, db: Session = Depends(get_db)):
    logging.info("DELETE FIGHTER: %s", fighter_id)

    fighter = db.query(models.Fighter).filter(
        models.Fighter.id == fighter_id
    ).first()

    if fighter is None:
        logging.error("Fighter %s not found", fighter_id)
        raise HTTPException(status_code=404, detail="Fighter not found")

    db.delete(fighter)
    db.commit()

    return {"message": "Fighter deleted"}
