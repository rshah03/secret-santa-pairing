"""Event management routes."""

from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException, status

from app.models.event import (
    EventCreate, EventResponse, EventDetailResponse,
    EventParticipantCreate, EventParticipantResponse
)
from app.models.pairing import PairingDetail, PairingAssignment
from app.models.user import UserResponse
from app.services.event_service import EventService
from app.services.pairing_service import PairingService
from app.core.dependencies import get_event_service, get_pairing_service, get_current_user


router = APIRouter(prefix="/events", tags=["Events"])


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
async def create_event(
    event_data: EventCreate,
    current_user: UserResponse,
    event_service: Annotated[EventService, Depends(get_event_service)]
):
# current_user: Annotated[UserResponse, Depends(get_current_user)],
#     event_service: Annotated[EventService, Depends(get_event_service)]z
    """Create a new Secret Santa event."""
    event = event_service.create_event(event_data, current_user.id)
    return event


@router.get("/{event_id}", response_model=EventDetailResponse)
async def get_event(
    event_id: str,
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    event_service: Annotated[EventService, Depends(get_event_service)]
):
    """Get event details with participants."""
    # Check if user is in event
    if not event_service.is_user_in_event(event_id, current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a participant in this event"
        )
    
    event = event_service.get_event_detail(event_id)
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found"
        )
    
    return event


@router.post("/{event_id}/participants", response_model=EventParticipantResponse, status_code=status.HTTP_201_CREATED)
async def add_participant(
    event_id: str,
    participant_data: EventParticipantCreate,
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    event_service: Annotated[EventService, Depends(get_event_service)]
):
    """Add a participant to an event (admin only)."""
    try:
        participant = event_service.add_participant(event_id, participant_data, current_user.id)
        return participant
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{event_id}/generate-pairs", response_model=List[PairingDetail])
async def generate_pairings(
    event_id: str,
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    pairing_service: Annotated[PairingService, Depends(get_pairing_service)]
):
    """Generate Secret Santa pairings for an event (admin only)."""
    try:
        pairings = pairing_service.generate_pairings(event_id, current_user.id)
        return pairings
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{event_id}/pairs", response_model=List[PairingDetail])
async def get_all_pairings(
    event_id: str,
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    pairing_service: Annotated[PairingService, Depends(get_pairing_service)]
):
    """Get all pairings for an event (admin only)."""
    try:
        pairings = pairing_service.get_all_pairings(event_id, current_user.id)
        return pairings
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.get("/{event_id}/my-assignment", response_model=PairingAssignment)
async def get_my_assignment(
    event_id: str,
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    pairing_service: Annotated[PairingService, Depends(get_pairing_service)]
):
    """Get your Secret Santa assignment."""
    try:
        assignment = pairing_service.get_my_assignment(event_id, current_user.id)
        if not assignment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No assignment found. Pairings may not be generated yet."
            )
        return assignment
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
