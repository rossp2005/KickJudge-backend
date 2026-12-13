from pydantic import BaseModel, Field, ConfigDict
from typing import Literal


# fighter details
class FighterBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=1, max_length=50)
    weight_class: str = Field(min_length=1, max_length=20)


# create fighter
class FighterCreate(FighterBase):
    pass


# update fighter
class FighterUpdate(FighterBase):
    pass


# fighter response
class FighterResponse(FighterBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


# create user
class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=128)
    role: Literal["admin", "judge"] = "judge"


# login details
class UserLogin(BaseModel):
    username: str
    password: str


# user response
class UserResponse(BaseModel):
    id: int
    username: str
    role: str

    model_config = ConfigDict(from_attributes=True)


# login token
class Token(BaseModel):
    access_token: str
    token_type: str


# create match
class MatchCreate(BaseModel):
    red_fighter_id: int = Field(gt=0)
    blue_fighter_id: int = Field(gt=0)
    rounds: int = Field(default=3, ge=1, le=5)


# match response
class MatchResponse(MatchCreate):
    id: int
    current_round: int
    status: str
    winner: str | None
    decision: str | None
    phase: str
    ends_at: float | None
    paused_seconds: float | None

    model_config = ConfigDict(from_attributes=True)


# submit score
class ScoreCreate(BaseModel):
    corner: Literal["red", "blue"]
    points: Literal[1, 2]
    round_number: int = Field(ge=1, le=5)


# score response
class ScoreResponse(ScoreCreate):
    id: int
    match_id: int
    judge_id: int

    model_config = ConfigDict(from_attributes=True)
