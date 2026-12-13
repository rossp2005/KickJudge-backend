from sqlalchemy import Column, Integer, String, ForeignKey, Float
from .database import Base


# fighter table
class Fighter(Base):
    __tablename__ = "fighters"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    country = Column(String(50), nullable=False)
    weight_class = Column(String(20), nullable=False)


# user table
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="judge")


# match table
class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)

    red_fighter_id = Column(
        Integer, ForeignKey("fighters.id"), nullable=False
    )
    blue_fighter_id = Column(
        Integer, ForeignKey("fighters.id"), nullable=False
    )

    rounds = Column(Integer, nullable=False, default=3)
    current_round = Column(Integer, nullable=False, default=1)
    status = Column(String(20), nullable=False, default="pending")
    winner = Column(String(10), nullable=True)
    decision = Column(String(20), nullable=True)

    # timer details
    phase = Column(String(20), nullable=False, default="round")
    ends_at = Column(Float, nullable=True)
    paused_seconds = Column(Float, nullable=True)


# score table
class Score(Base):
    __tablename__ = "scores"

    id = Column(Integer, primary_key=True, index=True)

    match_id = Column(
        Integer, ForeignKey("matches.id"), nullable=False
    )
    judge_id = Column(
        Integer, ForeignKey("users.id"), nullable=False
    )

    round_number = Column(Integer, nullable=False)
    corner = Column(String(10), nullable=False)
    points = Column(Integer, nullable=False)
