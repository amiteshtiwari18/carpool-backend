from pydantic import BaseModel

class NodalPointCreate(BaseModel):
    name: str
    latitude: float
    longitude: float
    city: str = None

    class Config:
        orm_mode = True

class NodalPointResponse(BaseModel):
    id: int
    name: str
    latitude: float
    longitude: float
    city: str = None

    class Config:
        orm_mode = True