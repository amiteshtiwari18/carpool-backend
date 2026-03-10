from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from ..database import SessionLocal
from ..models.ride_models import RideDB, RidePassengerDB
from ..models.driver_models import DriverDB
from ..models.user_models import UserDB
from ..models.passenger_ride_request_models import PassengerRideRequestDB
from ..schemas.ride_schema import RideRequest, RideResponse, RidePassengerRequest, RidePassengerResponse
from ..schemas.passenger_ride_request_schema import PassengerRideRequestCreate, PassengerRideRequestResponse
from typing import List
import datetime

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/rides", response_model=RideResponse)
def create_ride(ride: RideRequest, db: Session = Depends(get_db)):
    # Check if driver exists
    driver = db.query(DriverDB).filter(DriverDB.id == ride.driver_id).first()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")
    
    # Check if nodal points exist
    boarding_point = db.query(NodalPointDB).filter(NodalPointDB.id == ride.boarding_point_id).first()
    if not boarding_point:
        raise HTTPException(status_code=404, detail="Boarding point not found")
    
    drop_point = db.query(NodalPointDB).filter(NodalPointDB.id == ride.drop_point_id).first()
    if not drop_point:
        raise HTTPException(status_code=404, detail="Drop point not found")
    
    db_ride = RideDB(
        driver_id=ride.driver_id,
        source=ride.source,
        destination=ride.destination,
        boarding_point_id=ride.boarding_point_id,
        drop_point_id=ride.drop_point_id,
        pickup_time=ride.pickup_time,
        estimated_drop_time=ride.estimated_drop_time,
        eta=ride.eta,
        seats_available=ride.seats_available
    )
    db.add(db_ride)
    db.commit()
    db.refresh(db_ride)
    
    # Load passengers (empty initially)
    passengers = []
    
    return RideResponse(
        id=db_ride.id,
        driver_id=db_ride.driver_id,
        driver_name=driver.user.name,
        car_model=driver.car_model,
        source=db_ride.source,
        destination=db_ride.destination,
        boarding_point=boarding_point.name,
        drop_point=drop_point.name,
        pickup_time=db_ride.pickup_time,
        estimated_drop_time=db_ride.estimated_drop_time,
        eta=db_ride.eta,
        seats_available=db_ride.seats_available,
        status=db_ride.status,
        created_at=db_ride.created_at,
        passengers=passengers
    )

@router.post("/ride-passengers", response_model=RidePassengerResponse)
def join_ride(request: RidePassengerRequest, db: Session = Depends(get_db)):
    # Check if ride exists
    ride = db.query(RideDB).filter(RideDB.id == request.ride_id).first()
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found")
    
    # Check if passenger exists
    passenger = db.query(UserDB).filter(UserDB.id == request.passenger_id).first()
    if not passenger:
        raise HTTPException(status_code=404, detail="Passenger not found")
    
    # Check if already joined
    existing = db.query(RidePassengerDB).filter(
        RidePassengerDB.ride_id == request.ride_id,
        RidePassengerDB.passenger_id == request.passenger_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already joined this ride")
    
    db_passenger = RidePassengerDB(
        ride_id=request.ride_id,
        passenger_id=request.passenger_id
    )
    db.add(db_passenger)
    db.commit()
    db.refresh(db_passenger)
    
    return RidePassengerResponse(
        id=db_passenger.id,
        ride_id=db_passenger.ride_id,
        passenger_id=db_passenger.passenger_id,
        passenger_name=passenger.name,
        status=db_passenger.status,
        joined_at=db_passenger.joined_at
    )

@router.get("/rides", response_model=List[RideResponse])
def get_rides(source: str = None, destination: str = None, db: Session = Depends(get_db)):
    query = db.query(RideDB).options(
        joinedload(RideDB.driver_profile).joinedload(DriverDB.user),
        joinedload(RideDB.passengers).joinedload(RidePassengerDB.passenger),
        joinedload(RideDB.boarding_point),
        joinedload(RideDB.drop_point)
    )
    
    if source:
        query = query.filter(RideDB.source == source)
    if destination:
        query = query.filter(RideDB.destination == destination)
    
    # Order by most recent and limit to top 10
    rides = query.order_by(RideDB.created_at.desc()).limit(10).all()
    
    result = []
    for ride in rides:
        passengers = [
            RidePassengerResponse(
                id=p.id,
                ride_id=p.ride_id,
                passenger_id=p.passenger_id,
                passenger_name=p.passenger.name,
                status=p.status,
                joined_at=p.joined_at
            ) for p in ride.passengers
        ]
        result.append(RideResponse(
            id=ride.id,
            driver_id=ride.driver_id,
            driver_name=ride.driver_profile.user.name,
            car_model=ride.driver_profile.car_model,
            source=ride.source,
            destination=ride.destination,
            boarding_point=ride.boarding_point.name if ride.boarding_point else None,
            drop_point=ride.drop_point.name if ride.drop_point else None,
            pickup_time=ride.pickup_time,
            estimated_drop_time=ride.estimated_drop_time,
            eta=ride.eta,
            seats_available=ride.seats_available,
            status=ride.status,
            created_at=ride.created_at,
            passengers=passengers
        ))
    return result

@router.get("/rides/{ride_id}", response_model=RideResponse)
def get_ride(ride_id: int, db: Session = Depends(get_db)):
    ride = db.query(RideDB).options(
        joinedload(RideDB.driver_profile).joinedload(DriverDB.user),
        joinedload(RideDB.passengers).joinedload(RidePassengerDB.passenger),
        joinedload(RideDB.boarding_point),
        joinedload(RideDB.drop_point)
    ).filter(RideDB.id == ride_id).first()
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found")
    
    passengers = [
        RidePassengerResponse(
            id=p.id,
            ride_id=p.ride_id,
            passenger_id=p.passenger_id,
            passenger_name=p.passenger.name,
            status=p.status,
            joined_at=p.joined_at
        ) for p in ride.passengers
    ]
    
    return RideResponse(
        id=ride.id,
        driver_id=ride.driver_id,
        driver_name=ride.driver_profile.user.name,
        car_model=ride.driver_profile.car_model,
        source=ride.source,
        destination=ride.destination,
        boarding_point=ride.boarding_point.name if ride.boarding_point else None,
        drop_point=ride.drop_point.name if ride.drop_point else None,
        pickup_time=ride.pickup_time,
        estimated_drop_time=ride.estimated_drop_time,
        eta=ride.eta,
        seats_available=ride.seats_available,
        status=ride.status,
        created_at=ride.created_at,
        passengers=passengers
    )

@router.put("/ride-passengers/{passenger_id}/accept")
def accept_passenger(passenger_id: int, db: Session = Depends(get_db)):
    passenger_entry = db.query(RidePassengerDB).filter(RidePassengerDB.id == passenger_id).first()
    if not passenger_entry:
        raise HTTPException(status_code=404, detail="Passenger entry not found")
    
    # Get the ride to check seats
    ride = db.query(RideDB).filter(RideDB.id == passenger_entry.ride_id).first()
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found")
    
    if ride.seats_available <= 0:
        raise HTTPException(status_code=400, detail="No seats available")
    
    passenger_entry.status = "accepted"
    ride.seats_available -= 1
    db.commit()
    return {"message": "Passenger accepted, seat booked"}

@router.put("/ride-passengers/{passenger_id}/reject")
def reject_passenger(passenger_id: int, db: Session = Depends(get_db)):
    passenger_entry = db.query(RidePassengerDB).filter(RidePassengerDB.id == passenger_id).first()
    if not passenger_entry:
        raise HTTPException(status_code=404, detail="Passenger entry not found")
    
    passenger_entry.status = "rejected"
    db.commit()
    return {"message": "Passenger rejected"}

@router.post("/passenger-ride-requests", response_model=PassengerRideRequestResponse)
def create_passenger_ride_request(request: PassengerRideRequestCreate, db: Session = Depends(get_db)):
    # Check if passenger exists
    passenger = db.query(UserDB).filter(UserDB.id == request.passenger_id).first()
    if not passenger:
        raise HTTPException(status_code=404, detail="Passenger not found")
    
    db_request = PassengerRideRequestDB(
        passenger_id=request.passenger_id,
        source=request.source,
        destination=request.destination,
        requested_pickup_time=request.requested_pickup_time
    )
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    
    return PassengerRideRequestResponse(
        id=db_request.id,
        passenger_id=db_request.passenger_id,
        passenger_name=passenger.name,
        source=db_request.source,
        destination=db_request.destination,
        requested_pickup_time=db_request.requested_pickup_time,
        status=db_request.status,
        created_at=db_request.created_at
    )

@router.get("/passenger-ride-requests", response_model=list[PassengerRideRequestResponse])
def get_passenger_ride_requests(db: Session = Depends(get_db)):
    requests = db.query(PassengerRideRequestDB).options(joinedload(PassengerRideRequestDB.passenger)).all()
    return [
        PassengerRideRequestResponse(
            id=r.id,
            passenger_id=r.passenger_id,
            passenger_name=r.passenger.name,
            source=r.source,
            destination=r.destination,
            requested_pickup_time=r.requested_pickup_time,
            status=r.status,
            created_at=r.created_at
        ) for r in requests
    ]

@router.put("/passenger-ride-requests/{request_id}/match")
def match_passenger_ride_request(request_id: int, ride_id: int, db: Session = Depends(get_db)):
    request = db.query(PassengerRideRequestDB).filter(PassengerRideRequestDB.id == request_id).first()
    if not request:
        raise HTTPException(status_code=404, detail="Ride request not found")
    
    ride = db.query(RideDB).filter(RideDB.id == ride_id).first()
    if not ride:
        raise HTTPException(status_code=404, detail="Ride not found")
    
    if ride.seats_available <= 0:
        raise HTTPException(status_code=400, detail="No seats available")
    
    # Add passenger to ride
    ride_passenger = RidePassengerDB(ride_id=ride_id, passenger_id=request.passenger_id, status="accepted")
    db.add(ride_passenger)
    
    # Update request status and decrement seats
    request.status = "matched"
    ride.seats_available -= 1
    db.commit()
    
    return {"message": "Passenger matched to ride, seat booked"}

