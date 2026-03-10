from sqlalchemy import Column, Integer, String, Float
from ..database import Base

class NodalPointDB(Base):
    __tablename__ = "nodal_points"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    latitude = Column(Float)
    longitude = Column(Float)
    city = Column(String)  # Optional, for grouping