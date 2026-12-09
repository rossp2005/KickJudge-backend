from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from database import engine, SessionLocal


# create database tables
models.Base.metadata.create_all(bind=engine)


# create app
app = FastAPI()


# open and close database session
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# home route to check backend is running
@app.get("/")
def home():
    return {"message": "KickJudge backend is running"}


# health check route
@app.get("/health")
def health():
    return {"status": "ok"}


# add a new fighter
@app.post("/fighters", response_model=schemas.FighterResponse, status_code=201)
def create_fighter(fighter: schemas.FighterCreate, db: Session = Depends(get_db)):
    new_fighter = models.Fighter(
        name=fighter.name,
        country=fighter.country,
        weight_class=fighter.weight_class
    )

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


# update fighter details
@app.put("/fighters/{fighter_id}", response_model=schemas.FighterResponse)
def update_fighter(
    fighter_id: int,
    updated_fighter: schemas.FighterUpdate,
    db: Session = Depends(get_db)
):
    fighter = db.query(models.Fighter).filter(
        models.Fighter.id == fighter_id
    ).first()

    if fighter is None:
        raise HTTPException(status_code=404, detail="Fighter not found")

    fighter.name = updated_fighter.name
    fighter.country = updated_fighter.country
    fighter.weight_class = updated_fighter.weight_class

    db.commit()
    db.refresh(fighter)

    return fighter


# delete fighter
@app.delete("/fighters/{fighter_id}")
def delete_fighter(fighter_id: int, db: Session = Depends(get_db)):
    fighter = db.query(models.Fighter).filter(
        models.Fighter.id == fighter_id
    ).first()

    if fighter is None:
        raise HTTPException(status_code=404, detail="Fighter not found")

    db.delete(fighter)
    db.commit()

    return {"message": "Fighter deleted"}