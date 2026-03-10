from pydantic import BaseModel
import datetime

class PassengerRideRequestCreate(BaseModel):
    passenger_id: int
    source: str
    destination: str
    requested_pickup_time: datetime.datetime

    class Config:
        orm_mode = True

class PassengerRideRequestResponse(BaseModel):
    id: int
    passenger_id: int
    passenger_name: str
    source: str
    destination: str
    requested_pickup_time: datetime.datetime
    status: str
    created_at: datetime.datetime

    class Config:
        orm_mode = True