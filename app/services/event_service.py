"""Event management service."""

from typing import List, Optional

from app.storage.facade import StorageFacade
from app.models.event import (
    EventCreate, EventResponse, EventParticipantCreate,
    EventParticipantResponse, EventDetailResponse, ParticipantRole
)
from app.models.user import UserResponse


class EventService:
    """Service for managing events and participants."""
    
    def __init__(self, storage: StorageFacade):
        self.storage = storage
    
    def create_event(self, event_data: EventCreate, admin_id: str) -> EventResponse:
        """Create a new event with the creator as admin."""
        # Create event
        event_dict = {
            "name": event_data.name,
            "description": event_data.description,
            "admin_id": admin_id
        }
        created_event = self.storage.create_event(event_dict)
        
        # Add creator as admin participant
        participant_dict = {
            "event_id": created_event["id"],
            "user_id": admin_id,
            "role": ParticipantRole.ADMIN.value
        }
        self.storage.add_participant(participant_dict)
        
        return EventResponse(**created_event)
    
    def get_event(self, event_id: str) -> Optional[EventResponse]:
        """Get an event by ID."""
        event = self.storage.get_event_by_id(event_id)
        if event:
            return EventResponse(**event)
        return None
    
    def get_event_detail(self, event_id: str) -> Optional[EventDetailResponse]:
        """Get event with participants."""
        event = self.storage.get_event_by_id(event_id)
        if not event:
            return None
        
        participants = self.storage.list_event_participants(event_id)
        participant_responses = [EventParticipantResponse(**p) for p in participants]
        
        return EventDetailResponse(
            **event,
            participants=participant_responses
        )
    
    def add_participant(
        self,
        event_id: str,
        participant_data: EventParticipantCreate,
        requesting_user_id: str
    ) -> EventParticipantResponse:
        """Add a participant to an event (admin only)."""
        # Check if requesting user is admin
        if not self.storage.is_user_admin(event_id, requesting_user_id):
            raise PermissionError("Only event admins can add participants")
        
        # Check if event exists
        event = self.storage.get_event_by_id(event_id)
        if not event:
            raise ValueError("Event not found")
        
        # Check if user exists
        user = self.storage.get_user_by_id(participant_data.user_id)
        if not user:
            raise ValueError("User not found")
        
        # Check if user is already a participant
        if self.storage.is_user_in_event(event_id, participant_data.user_id):
            raise ValueError("User is already a participant in this event")
        
        # Add participant
        participant_dict = {
            "event_id": event_id,
            "user_id": participant_data.user_id,
            "role": participant_data.role.value
        }
        created_participant = self.storage.add_participant(participant_dict)
        
        return EventParticipantResponse(**created_participant)
    
    def is_user_in_event(self, event_id: str, user_id: str) -> bool:
        """Check if a user is a participant in an event."""
        return self.storage.is_user_in_event(event_id, user_id)
    
    def is_user_admin(self, event_id: str, user_id: str) -> bool:
        """Check if a user is an admin of an event."""
        return self.storage.is_user_admin(event_id, user_id)
    
    def get_participants(self, event_id: str) -> List[EventParticipantResponse]:
        """Get all participants for an event."""
        participants = self.storage.list_event_participants(event_id)
        return [EventParticipantResponse(**p) for p in participants]
