from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models.nodal_points_models import NodalPointDB
from ..schemas.nodal_points_schema import NodalPointCreate, NodalPointResponse
import math

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371  # Earth radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

@router.post("/nodal-points", response_model=NodalPointResponse)
def create_nodal_point(point: NodalPointCreate, db: Session = Depends(get_db)):
    # Check if already exists
    existing = db.query(NodalPointDB).filter(NodalPointDB.name == point.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Nodal point already exists")
    
    db_point = NodalPointDB(name=point.name, latitude=point.latitude, longitude=point.longitude, city=point.city)
    db.add(db_point)
    db.commit()
    db.refresh(db_point)
    return NodalPointResponse(id=db_point.id, name=db_point.name, latitude=db_point.latitude, longitude=db_point.longitude, city=db_point.city)

@router.get("/nodal-points", response_model=list[NodalPointResponse])
def get_nodal_points(db: Session = Depends(get_db)):
    points = db.query(NodalPointDB).all()
    return [NodalPointResponse(id=p.id, name=p.name, latitude=p.latitude, longitude=p.longitude, city=p.city) for p in points]

@router.get("/nodal-points/nearest", response_model=list[NodalPointResponse])
def get_nearest_nodal_points(lat: float, lng: float, limit: int = 5, db: Session = Depends(get_db)):
    points = db.query(NodalPointDB).all()
    # Calculate distances
    points_with_distance = [
        (p, haversine_distance(lat, lng, p.latitude, p.longitude)) for p in points
    ]
    # Sort by distance
    points_with_distance.sort(key=lambda x: x[1])
    # Take top limit
    nearest = points_with_distance[:limit]
    return [
        NodalPointResponse(id=p.id, name=p.name, latitude=p.latitude, longitude=p.longitude, city=p.city) for p, dist in nearest
    ]