from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from ..database import Base

class UserDB(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    password = Column(String)  # In real app, hash this

    # Relationships
    driver_profile = relationship("DriverDB", back_populates="user", uselist=False)
    passenger_rides = relationship("RidePassengerDB", back_populates="passenger")
    ride_requests = relationship("PassengerRideRequestDB", back_populates="passenger")