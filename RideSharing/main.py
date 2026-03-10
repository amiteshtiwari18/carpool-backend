from fastapi import FastAPI
from .database import create_tables
from .api.user_routes import router as user_router
from .api.driver_routes import router as driver_router
from .api.ride_routes import router as ride_router
from .api.nodal_points_routes import router as nodal_points_router

app = FastAPI(title="Ride Sharing API")

app.include_router(user_router)
app.include_router(driver_router)
app.include_router(ride_router)
app.include_router(nodal_points_router)

create_tables()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)