from sqlalchemy import Column, Integer, String
from database import Base


# fighter table
class Fighter(Base):
    __tablename__ = "fighters"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    country = Column(String(50), nullable=False)
    weight_class = Column(String(20), nullable=False)