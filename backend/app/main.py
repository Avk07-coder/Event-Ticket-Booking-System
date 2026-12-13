import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine, SessionLocal
from . import models
from .security import hash_password
from .routers import auth, events, bookings

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Event Ticket Booking API", version="1.0.0", description="JWT-secured event discovery, ticket booking and administration API.",
              swagger_ui_parameters={"persistAuthorization": True})
origins = [item.strip() for item in os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(auth.router)
app.include_router(events.router)
app.include_router(bookings.router)

@app.get("/", tags=["System"])
def root():
    return {"message": "Event Ticket Booking API is running", "docs": "/docs", "health": "/health"}

@app.get("/health", tags=["System"])
def health():
    return {"status": "healthy"}

@app.on_event("startup")
def create_initial_admin():
    email = os.getenv("ADMIN_EMAIL", "admin@example.com").lower()
    password = os.getenv("ADMIN_PASSWORD", "Admin@12345")
    db = SessionLocal()
    try:
        if not db.query(models.User).filter(models.User.email == email).first():
            db.add(models.User(name="System Admin", email=email, hashed_password=hash_password(password), role="admin"))
            db.commit()
    finally:
        db.close()
