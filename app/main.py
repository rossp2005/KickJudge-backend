from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import logging

from .database import engine
from . import models, schemas
from .auth import verify_password, create_token
from .dependencies import get_db, get_current_user, require_admin
from .matches import router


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


# add match routes
app.include_router(router)


# home route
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

    return {
        "access_token": create_token(account.username),
        "token_type": "bearer"
    }


# get logged in user
@app.get("/me", response_model=schemas.UserResponse)
def get_me(user: models.User = Depends(get_current_user)):
    return user


# add new fighter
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
    return db.query(models.Fighter).all()


# get fighter by id
@app.get("/fighters/{fighter_id}", response_model=schemas.FighterResponse)
def get_fighter(fighter_id: int, db: Session = Depends(get_db)):
    fighter = db.query(models.Fighter).filter(
        models.Fighter.id == fighter_id
    ).first()

    if fighter is None:
        raise HTTPException(status_code=404, detail="Fighter not found")

    return fighter


# update fighter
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
    fighter = get_fighter(fighter_id, db)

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
    fighter = get_fighter(fighter_id, db)

    # check fighter is not linked to match
    match = db.query(models.Match).filter(
        (models.Match.red_fighter_id == fighter_id) |
        (models.Match.blue_fighter_id == fighter_id)
    ).first()

    if match:
        raise HTTPException(
            status_code=409,
            detail="Fighter is linked to a match"
        )

    db.delete(fighter)
    db.commit()

    return {"message": "Fighter deleted"}
