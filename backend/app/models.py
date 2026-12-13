from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default="customer", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    bookings = relationship("Booking", back_populates="user", cascade="all, delete-orphan")

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True)
    event_code = Column(String(40), unique=True, index=True, nullable=False)
    name = Column(String(160), nullable=False, index=True)
    venue = Column(String(180), nullable=False, index=True)
    category = Column(String(60), nullable=False, index=True)
    description = Column(String(2000), default="")
    starts_at = Column(DateTime, nullable=False, index=True)
    ticket_price = Column(Float, nullable=False)
    seats_available = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    bookings = relationship("Booking", back_populates="event")

class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (UniqueConstraint("id", name="uq_booking_id"),)
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    event_id = Column(Integer, ForeignKey("events.id", ondelete="CASCADE"), nullable=False, index=True)
    tickets = Column(Integer, nullable=False)
    total_price = Column(Float, nullable=False)
    booked_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(String(20), default="confirmed", nullable=False)
    user = relationship("User", back_populates="bookings")
    event = relationship("Event", back_populates="bookings")
