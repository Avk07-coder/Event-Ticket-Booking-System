from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field

from .timeutils import UtcInput, UtcOutput

Category = Literal["concert", "conference", "sports", "theatre"]

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: EmailStr
    role: str

class Token(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": {
        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.<payload>.<signature>",
        "token_type": "Bearer",
        "user": {"id": 1, "name": "System Admin", "email": "admin@example.com", "role": "admin"},
    }})
    access_token: str
    token_type: str = "Bearer"
    user: UserOut

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class EventCreate(BaseModel):
    event_code: str = Field(min_length=2, max_length=40)
    name: str = Field(min_length=2, max_length=160)
    venue: str = Field(min_length=2, max_length=180)
    category: Category
    description: str = Field(default="", max_length=2000)
    starts_at: UtcInput
    ticket_price: float = Field(ge=0)
    seats_available: int = Field(ge=0)

class EventUpdate(BaseModel):
    event_code: str | None = Field(default=None, min_length=2, max_length=40)
    name: str | None = Field(default=None, min_length=2, max_length=160)
    venue: str | None = Field(default=None, min_length=2, max_length=180)
    category: Category | None = None
    description: str | None = Field(default=None, max_length=2000)
    starts_at: UtcInput | None = None
    ticket_price: float | None = Field(default=None, ge=0)
    seats_available: int | None = Field(default=None, ge=0)

class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    event_code: str
    name: str
    venue: str
    category: str
    description: str
    starts_at: UtcOutput
    ticket_price: float
    seats_available: int

class TicketRequest(BaseModel):
    tickets: int = Field(ge=1)

class SeatsRequest(BaseModel):
    seats: int = Field(gt=0)

class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    event_id: int
    tickets: int
    total_price: float
    booked_at: UtcOutput
    status: str
    event: EventOut
