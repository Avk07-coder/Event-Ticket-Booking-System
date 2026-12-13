from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import update
from ..database import get_db
from .. import models, schemas
from ..dependencies import FORBIDDEN, UNAUTHORIZED, get_current_user

router = APIRouter(prefix="/api", tags=["Bookings"], responses=UNAUTHORIZED)

@router.post("/events/{event_id}/book", response_model=schemas.BookingOut, status_code=201)
def book_event(event_id: int, payload: schemas.TicketRequest, db: Session = Depends(get_db), user=Depends(get_current_user)):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if not event: raise HTTPException(status_code=404, detail="Event not found")
    if event.starts_at <= datetime.utcnow(): raise HTTPException(status_code=400, detail="This event has already started")
    # Atomic conditional update prevents two concurrent requests from overselling tickets.
    result = db.execute(update(models.Event).where(models.Event.id == event_id, models.Event.seats_available >= payload.tickets)
                        .values(seats_available=models.Event.seats_available - payload.tickets))
    if result.rowcount != 1:
        db.rollback()
        raise HTTPException(status_code=400, detail="Not enough seats available")
    booking = models.Booking(user_id=user.id, event_id=event_id, tickets=payload.tickets,
                             total_price=round(event.ticket_price * payload.tickets, 2), status="confirmed")
    db.add(booking); db.commit()
    return db.query(models.Booking).options(joinedload(models.Booking.event)).filter(models.Booking.id == booking.id).first()

@router.get("/bookings/me", response_model=list[schemas.BookingOut])
def my_bookings(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return db.query(models.Booking).options(joinedload(models.Booking.event)).filter(models.Booking.user_id == user.id).order_by(models.Booking.booked_at.desc()).all()

@router.post("/bookings/{booking_id}/cancel", response_model=schemas.BookingOut, responses=FORBIDDEN)
def cancel_booking(booking_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    booking = db.query(models.Booking).options(joinedload(models.Booking.event)).filter(models.Booking.id == booking_id).first()
    if not booking: raise HTTPException(status_code=404, detail="Booking not found")
    if booking.user_id != user.id: raise HTTPException(status_code=403, detail="You can only cancel your own bookings")
    if booking.status == "cancelled": raise HTTPException(status_code=409, detail="Booking has already been cancelled")
    if booking.event.starts_at <= datetime.utcnow(): raise HTTPException(status_code=400, detail="Bookings cannot be cancelled after the event starts")
    booking.status = "cancelled"
    booking.event.seats_available += booking.tickets
    db.commit()
    return db.query(models.Booking).options(joinedload(models.Booking.event)).filter(models.Booking.id == booking_id).first()
