from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from sqlalchemy import text

from app.api.v1.endpoints import auth
from app.infrastructure.database import engine, Base
from app.models.user import User

# Create FastAPI application
app = FastAPI(
    title="Cloud Kitchen Platform API",
    description="Backend API for Cloud Kitchen and Subscription Meal Delivery Platform",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
Base.metadata.create_all(bind=engine)

app.include_router(
    auth.router,
    prefix="/api/v1/auth",
    tags=["Authentication"]
)
# Home route
@app.get("/")
def home():
    return {
        "message": "Cloud Kitchen API is running!"
    }


# Test Neon database connection
@app.get("/db-test")
def test_database():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "success",
            "message": "Neon database connected successfully!"
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
