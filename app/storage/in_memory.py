"""In-memory storage implementation."""

from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid
from threading import Lock

from app.storage.facade import StorageFacade


class InMemoryStorage(StorageFacade):
    """
    In-memory storage implementation using dictionaries.
    Thread-safe with basic locking for concurrent access.
    
    Data is lost when the application restarts.
    """
    
    def __init__(self):
        self._users: Dict[str, Dict[str, Any]] = {}
        self._events: Dict[str, Dict[str, Any]] = {}
        self._participants: Dict[str, Dict[str, Any]] = {}  # key: f"{event_id}:{user_id}"
        self._pairings: Dict[str, Dict[str, Any]] = {}  # key: f"{event_id}:{giver_id}"
        self._wishlists: Dict[str, Dict[str, Any]] = {}  # key: f"{event_id}:{user_id}"
        self._wishlist_tokens: Dict[str, str] = {}  # key: share_token, value: f"{event_id}:{user_id}"
        self._lock = Lock()
    
    # User operations
    def create_user(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            user_id = str(uuid.uuid4())
            user = {
                "id": user_id,
                "created_at": datetime.utcnow().isoformat(),
                **user_data
            }
            self._users[user_id] = user
            return user.copy()
    
    def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            user = self._users.get(user_id)
            return user.copy() if user else None
    
    def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            for user in self._users.values():
                if user.get("email") == email:
                    return user.copy()
            return None
    
    def list_users(self) -> List[Dict[str, Any]]:
        with self._lock:
            return [user.copy() for user in self._users.values()]
    
    # Event operations
    def create_event(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            event_id = str(uuid.uuid4())
            event = {
                "id": event_id,
                "created_at": datetime.utcnow().isoformat(),
                "status": "active",
                **event_data
            }
            self._events[event_id] = event
            return event.copy()
    
    def get_event_by_id(self, event_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            event = self._events.get(event_id)
            return event.copy() if event else None
    
    def list_events(self) -> List[Dict[str, Any]]:
        with self._lock:
            return [event.copy() for event in self._events.values()]
    
    def update_event(self, event_id: str, event_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        with self._lock:
            if event_id not in self._events:
                return None
            self._events[event_id].update(event_data)
            return self._events[event_id].copy()
    
    # Event participant operations
    def add_participant(self, participant_data: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            event_id = participant_data["event_id"]
            user_id = participant_data["user_id"]
            key = f"{event_id}:{user_id}"
            
            participant = {
                "id": str(uuid.uuid4()),
                "created_at": datetime.utcnow().isoformat(),
                **participant_data
            }
            self._participants[key] = participant
            return participant.copy()
    
    def get_participant(self, event_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            key = f"{event_id}:{user_id}"
            participant = self._participants.get(key)
            return participant.copy() if participant else None
    
    def list_event_participants(self, event_id: str) -> List[Dict[str, Any]]:
        with self._lock:
            return [
                p.copy() for p in self._participants.values()
                if p.get("event_id") == event_id
            ]
    
    def is_user_in_event(self, event_id: str, user_id: str) -> bool:
        with self._lock:
            key = f"{event_id}:{user_id}"
            return key in self._participants
    
    def is_user_admin(self, event_id: str, user_id: str) -> bool:
        with self._lock:
            key = f"{event_id}:{user_id}"
            participant = self._participants.get(key)
            return participant is not None and participant.get("role") == "admin"
    
    # Pairing operations
    def create_pairings(self, event_id: str, pairings: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        with self._lock:
            # Delete existing pairings for this event
            keys_to_delete = [k for k in self._pairings.keys() if k.startswith(f"{event_id}:")]
            for key in keys_to_delete:
                del self._pairings[key]
            
            # Create new pairings
            created_pairings = []
            for pairing_data in pairings:
                pairing_id = str(uuid.uuid4())
                giver_id = pairing_data["giver_id"]
                key = f"{event_id}:{giver_id}"
                
                pairing = {
                    "id": pairing_id,
                    "event_id": event_id,
                    "created_at": datetime.utcnow().isoformat(),
                    **pairing_data
                }
                self._pairings[key] = pairing
                created_pairings.append(pairing.copy())
            
            return created_pairings
    
    def get_pairing_for_giver(self, event_id: str, giver_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            key = f"{event_id}:{giver_id}"
            pairing = self._pairings.get(key)
            return pairing.copy() if pairing else None
    
    def list_event_pairings(self, event_id: str) -> List[Dict[str, Any]]:
        with self._lock:
            return [
                p.copy() for p in self._pairings.values()
                if p.get("event_id") == event_id
            ]
    
    def delete_event_pairings(self, event_id: str) -> None:
        with self._lock:
            keys_to_delete = [k for k in self._pairings.keys() if k.startswith(f"{event_id}:")]
            for key in keys_to_delete:
                del self._pairings[key]
    
    # Wishlist operations
    def create_or_update_wishlist(self, wishlist_data: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            event_id = wishlist_data["event_id"]
            user_id = wishlist_data["user_id"]
            key = f"{event_id}:{user_id}"
            
            # Check if wishlist exists
            existing = self._wishlists.get(key)
            
            if existing:
                # Update existing wishlist
                existing.update(wishlist_data)
                existing["updated_at"] = datetime.utcnow().isoformat()
                wishlist = existing
            else:
                # Create new wishlist
                wishlist = {
                    "id": str(uuid.uuid4()),
                    "created_at": datetime.utcnow().isoformat(),
                    **wishlist_data
                }
                self._wishlists[key] = wishlist
                
                # Index by share token if present
                if "share_token" in wishlist_data:
                    self._wishlist_tokens[wishlist_data["share_token"]] = key
            
            return wishlist.copy()
    
    def get_wishlist(self, event_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            key = f"{event_id}:{user_id}"
            wishlist = self._wishlists.get(key)
            return wishlist.copy() if wishlist else None
    
    def get_wishlist_by_token(self, share_token: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            key = self._wishlist_tokens.get(share_token)
            if key:
                wishlist = self._wishlists.get(key)
                return wishlist.copy() if wishlist else None
            return None
    
    def list_event_wishlists(self, event_id: str) -> List[Dict[str, Any]]:
        with self._lock:
            return [
                w.copy() for w in self._wishlists.values()
                if w.get("event_id") == event_id
            ]
