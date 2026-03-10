from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models.driver_models import DriverDB
from ..models.user_models import UserDB
from ..schemas.driver_schema import DriverCreate, DriverResponse

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/drivers", response_model=DriverResponse)
def create_driver(driver: DriverCreate, db: Session = Depends(get_db)):
    # Check if user exists
    user = db.query(UserDB).filter(UserDB.id == driver.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check if already a driver
    existing = db.query(DriverDB).filter(DriverDB.user_id == driver.user_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="User is already a driver")
    
    db_driver = DriverDB(
        user_id=driver.user_id,
        car_model=driver.car_model,
        license_number=driver.license_number
    )
    db.add(db_driver)
    db.commit()
    db.refresh(db_driver)
    return DriverResponse(
        id=db_driver.id,
        user_id=db_driver.user_id,
        car_model=db_driver.car_model,
        license_number=db_driver.license_number,
        rating=db_driver.rating
    )

@router.get("/drivers/{driver_id}", response_model=DriverResponse)
def get_driver(driver_id: int, db: Session = Depends(get_db)):
    driver = db.query(DriverDB).filter(DriverDB.id == driver_id).first()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    return DriverResponse(
        id=driver.id,
        user_id=driver.user_id,
        car_model=driver.car_model,
        license_number=driver.license_number,
        rating=driver.rating
    )