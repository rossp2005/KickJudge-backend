from pydantic import BaseModel, Field, ConfigDict


# fighter details
class FighterBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    country: str = Field(min_length=1, max_length=50)
    weight_class: str = Field(min_length=1, max_length=20)


# data needed to create a fighter
class FighterCreate(FighterBase):
    pass


# data needed to update a fighter
class FighterUpdate(FighterBase):
    pass


# fighter data returned by API
class FighterResponse(FighterBase):
    id: int

    model_config = ConfigDict(from_attributes=True)