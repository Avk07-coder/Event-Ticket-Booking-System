from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_
from ..database import get_db
from .. import models, schemas
from ..timeutils import UtcInput
from ..dependencies import FORBIDDEN, UNAUTHORIZED, get_current_user, require_admin

router = APIRouter(prefix="/api/events", tags=["Events"], responses=UNAUTHORIZED)

def _get_event_or_404(db: Session, event_id: int) -> models.Event:
    event = db.get(models.Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event

@router.get("", response_model=list[schemas.EventOut])
def list_events(db: Session = Depends(get_db), user=Depends(get_current_user)):
    return db.query(models.Event).filter(models.Event.starts_at >= datetime.utcnow()).order_by(models.Event.starts_at.asc()).all()

@router.get("/search", response_model=list[schemas.EventOut])
def search_events(name: str | None = None, venue: str | None = None, category: str | None = None,
                  date_from: UtcInput | None = None, date_to: UtcInput | None = None,
                  min_price: float | None = Query(default=None, ge=0), max_price: float | None = Query(default=None, ge=0),
                  db: Session = Depends(get_db), user=Depends(get_current_user)):
    query = db.query(models.Event).filter(models.Event.starts_at >= datetime.utcnow())
    if name: query = query.filter(models.Event.name.ilike(f"%{name.strip()}%"))
    if venue: query = query.filter(models.Event.venue.ilike(f"%{venue.strip()}%"))
    if category: query = query.filter(models.Event.category.ilike(f"%{category.strip()}%"))
    if date_from: query = query.filter(models.Event.starts_at >= date_from)
    if date_to: query = query.filter(models.Event.starts_at <= date_to)
    if min_price is not None: query = query.filter(models.Event.ticket_price >= min_price)
    if max_price is not None: query = query.filter(models.Event.ticket_price <= max_price)
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(status_code=422, detail="min_price cannot be greater than max_price")
    return query.order_by(models.Event.starts_at.asc()).all()

@router.post("", response_model=schemas.EventOut, status_code=201, responses=FORBIDDEN)
def create_event(payload: schemas.EventCreate, db: Session = Depends(get_db), admin=Depends(require_admin)):
    if db.query(models.Event).filter(models.Event.event_code == payload.event_code.strip().upper()).first():
        raise HTTPException(status_code=409, detail="Event code already exists")
    event_data = payload.model_dump()
    event_data["event_code"] = payload.event_code.strip().upper()
    event = models.Event(**event_data)
    db.add(event); db.commit(); db.refresh(event)
    return event

@router.put("/{event_id}", response_model=schemas.EventOut, responses=FORBIDDEN)
def update_event(event_id: int, payload: schemas.EventUpdate, db: Session = Depends(get_db), admin=Depends(require_admin)):
    event = _get_event_or_404(db, event_id)
    changes = payload.model_dump(exclude_unset=True)
    if "event_code" in changes:
        changes["event_code"] = changes["event_code"].strip().upper()
        duplicate = db.query(models.Event).filter(models.Event.event_code == changes["event_code"], models.Event.id != event_id).first()
        if duplicate: raise HTTPException(status_code=409, detail="Event code already exists")
    if "seats_available" in changes:
        booked = sum(b.tickets for b in event.bookings if b.status == "confirmed")
        if changes["seats_available"] < booked:
            raise HTTPException(status_code=400, detail="Seats cannot be lower than confirmed tickets")
    for key, value in changes.items(): setattr(event, key, value)
    db.commit(); db.refresh(event)
    return event

@router.delete("/{event_id}", status_code=204, responses=FORBIDDEN)
def delete_event(event_id: int, db: Session = Depends(get_db), admin=Depends(require_admin)):
    event = _get_event_or_404(db, event_id)
    if event.bookings:
        raise HTTPException(status_code=409, detail="Cannot delete an event that has booking history")
    db.delete(event); db.commit()

@router.post("/{event_id}/add-seats", response_model=schemas.EventOut, responses=FORBIDDEN)
def add_seats(event_id: int, payload: schemas.SeatsRequest, db: Session = Depends(get_db), admin=Depends(require_admin)):
    event = _get_event_or_404(db, event_id)
    event.seats_available += payload.seats
    db.commit(); db.refresh(event)
    return event
