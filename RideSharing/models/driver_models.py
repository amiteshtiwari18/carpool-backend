from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base

class DriverDB(Base):
    __tablename__ = "drivers"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    car_model = Column(String)
    license_number = Column(String, unique=True)
    rating = Column(Integer, default=5)  # e.g., 1-5 stars

    # Relationships
    user = relationship("UserDB", back_populates="driver_profile")
    driven_rides = relationship("RideDB", back_populates="driver_profile")