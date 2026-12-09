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
