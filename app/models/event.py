"""Event and participant models."""

from pydantic import BaseModel
from typing import Optional, List
from enum import Enum


class ParticipantRole(str, Enum):
    """Role of a participant in an event."""
    ADMIN = "admin"
    PARTICIPANT = "participant"


class EventCreate(BaseModel):
    """Schema for creating a new event."""
    name: str
    description: Optional[str] = None


class EventResponse(BaseModel):
    """Event model for API responses."""
    id: str
    name: str
    description: Optional[str] = None
    admin_id: str
    status: str
    created_at: str


class EventParticipantCreate(BaseModel):
    """Schema for adding a participant to an event."""
    user_id: str
    role: ParticipantRole = ParticipantRole.PARTICIPANT


class EventParticipantResponse(BaseModel):
    """Participant model for API responses."""
    id: str
    event_id: str
    user_id: str
    role: ParticipantRole
    created_at: str


class EventDetailResponse(BaseModel):
    """Detailed event response with participants."""
    id: str
    name: str
    description: Optional[str] = None
    admin_id: str
    status: str
    created_at: str
    participants: List[EventParticipantResponse]
