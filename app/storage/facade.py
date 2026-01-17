"""Storage facade interface for data persistence."""

from abc import ABC, abstractmethod
from typing import Optional, List, Dict, Any
from datetime import datetime


class StorageFacade(ABC):
    """
    Abstract interface for storage operations.
    
    To switch to a different storage backend (e.g., PostgreSQL with SQLAlchemy),
    create a new class that implements this interface and update the dependency
    injection in app/core/dependencies.py.
    """
    
    # User operations
    @abstractmethod
    def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new user and return the created user data."""
        pass
    
    @abstractmethod
    def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get a user by ID."""
        pass
    
    @abstractmethod
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get a user by email."""
        pass
    
    @abstractmethod
    def list_users(self) -> List[Dict[str, Any]]:
        """List all users."""
        pass
    
    # Event operations
    @abstractmethod
    def create_event(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new event and return the created event data."""
        pass
    
    @abstractmethod
    def get_event_by_id(self, event_id: str) -> Optional[Dict[str, Any]]:
        """Get an event by ID."""
        pass
    
    @abstractmethod
    def list_events(self) -> List[Dict[str, Any]]:
        """List all events."""
        pass
    
    @abstractmethod
    def update_event(self, event_id: str, event_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update an event."""
        pass
    
    # Event participant operations
    @abstractmethod
    def add_participant(self, participant_data: Dict[str, Any]) -> Dict[str, Any]:
        """Add a participant to an event."""
        pass
    
    @abstractmethod
    def get_participant(self, event_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """Get a participant by event_id and user_id."""
        pass
    
    @abstractmethod
    def list_event_participants(self, event_id: str) -> List[Dict[str, Any]]:
        """List all participants for an event."""
        pass
    
    @abstractmethod
    def is_user_in_event(self, event_id: str, user_id: str) -> bool:
        """Check if a user is a participant in an event."""
        pass
    
    @abstractmethod
    def is_user_admin(self, event_id: str, user_id: str) -> bool:
        """Check if a user is an admin of an event."""
        pass
    
    # Pairing operations
    @abstractmethod
    def create_pairings(self, event_id: str, pairings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Create multiple pairings for an event (replaces existing pairings)."""
        pass
    
    @abstractmethod
    def get_pairing_for_giver(self, event_id: str, giver_id: str) -> Optional[Dict[str, Any]]:
        """Get the pairing where the user is the giver."""
        pass
    
    @abstractmethod
    def list_event_pairings(self, event_id: str) -> List[Dict[str, Any]]:
        """List all pairings for an event."""
        pass
    
    @abstractmethod
    def delete_event_pairings(self, event_id: str) -> None:
        """Delete all pairings for an event."""
        pass
    
    # Wishlist operations
    @abstractmethod
    def create_or_update_wishlist(self, wishlist_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create or update a wishlist."""
        pass
    
    @abstractmethod
    def get_wishlist(self, event_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """Get a wishlist by event_id and user_id."""
        pass
    
    @abstractmethod
    def get_wishlist_by_token(self, share_token: str) -> Optional[Dict[str, Any]]:
        """Get a wishlist by share token."""
        pass
    
    @abstractmethod
    def list_event_wishlists(self, event_id: str) -> List[Dict[str, Any]]:
        """List all wishlists for an event."""
        pass
