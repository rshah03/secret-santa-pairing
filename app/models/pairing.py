"""Secret Santa pairing models."""

from pydantic import BaseModel
from typing import Optional


class SecretSantaPair(BaseModel):
    """Secret Santa pairing model."""
    id: str
    event_id: str
    giver_id: str
    receiver_id: str
    created_at: str


class PairingAssignment(BaseModel):
    """Assignment response for a participant (only shows receiver)."""
    receiver_id: str
    receiver_name: str


class PairingDetail(BaseModel):
    """Detailed pairing information (admin only)."""
    id: str
    giver_id: str
    giver_name: str
    receiver_id: str
    receiver_name: str
