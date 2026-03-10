from pydantic import BaseModel
from typing import Optional, List
import datetime

class RideRequest(BaseModel):
    driver_id: int  # This is DriverDB.id now
    source: str
    destination: str
    boarding_point_id: int
    drop_point_id: int
    pickup_time: datetime.datetime
    estimated_drop_time: datetime.datetime
    eta: datetime.datetime
    seats_available: int = 4

    class Config:
        orm_mode = True

class RideResponse(BaseModel):
    id: int
    driver_id: int
    driver_name: str  # From user.name via driver_profile.user
    car_model: str
    source: str
    destination: str
    boarding_point: str  # Name of the nodal point
    drop_point: str  # Name of the nodal point
    pickup_time: datetime.datetime
    estimated_drop_time: datetime.datetime
    eta: datetime.datetime
    seats_available: int
    status: str
    created_at: datetime.datetime
    passengers: List["RidePassengerResponse"] = []

    class Config:
        orm_mode = True

class RidePassengerRequest(BaseModel):
    ride_id: int
    passenger_id: int

    class Config:
        orm_mode = True

class RidePassengerResponse(BaseModel):
    id: int
    ride_id: int
    passenger_id: int
    passenger_name: str
    status: str
    joined_at: datetime.datetime

    class Config:
        orm_mode = True