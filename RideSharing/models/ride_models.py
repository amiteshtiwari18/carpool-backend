from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base
import datetime

class RideDB(Base):
    __tablename__ = "rides"
    id = Column(Integer, primary_key=True, index=True)
    driver_id = Column(Integer, ForeignKey("drivers.id"))
    source = Column(String)
    destination = Column(String)
    boarding_point_id = Column(Integer, ForeignKey("nodal_points.id"))
    drop_point_id = Column(Integer, ForeignKey("nodal_points.id"))
    pickup_time = Column(DateTime)
    estimated_drop_time = Column(DateTime)
    eta = Column(DateTime)  # Estimated Time of Arrival
    seats_available = Column(Integer, default=4)
    status = Column(String, default="active")  # active, completed, cancelled
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    driver_profile = relationship("DriverDB", back_populates="driven_rides")
    passengers = relationship("RidePassengerDB", back_populates="ride")
    boarding_point = relationship("NodalPointDB", foreign_keys=[boarding_point_id])
    drop_point = relationship("NodalPointDB", foreign_keys=[drop_point_id])

class RidePassengerDB(Base):
    __tablename__ = "ride_passengers"
    id = Column(Integer, primary_key=True, index=True)
    ride_id = Column(Integer, ForeignKey("rides.id"))
    passenger_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String, default="requested")  # requested, accepted, rejected
    joined_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    ride = relationship("RideDB", back_populates="passengers")
    passenger = relationship("UserDB", back_populates="passenger_rides")