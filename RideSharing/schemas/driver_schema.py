from pydantic import BaseModel

class DriverCreate(BaseModel):
    user_id: int
    car_model: str
    license_number: str

    class Config:
        orm_mode = True

class DriverResponse(BaseModel):
    id: int
    user_id: int
    car_model: str
    license_number: str
    rating: int

    class Config:
        orm_mode = True