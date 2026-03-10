from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from ..database import Base
import datetime

class PassengerRideRequestDB(Base):
    __tablename__ = "passenger_ride_requests"
    id = Column(Integer, primary_key=True, index=True)
    passenger_id = Column(Integer, ForeignKey("users.id"))
    source = Column(String)
    destination = Column(String)
    requested_pickup_time = Column(DateTime)
    status = Column(String, default="pending")  # pending, matched, cancelled
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    passenger = relationship("UserDB", back_populates="ride_requests")