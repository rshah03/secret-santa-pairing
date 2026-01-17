"""Secret Santa pairing service."""

from typing import List, Optional
import random

from app.storage.facade import StorageFacade
from app.models.pairing import PairingAssignment, PairingDetail


class PairingService:
    """Service for generating and managing Secret Santa pairings."""
    
    def __init__(self, storage: StorageFacade):
        self.storage = storage
    
    def generate_pairings(self, event_id: str, requesting_user_id: str) -> List[PairingDetail]:
        """
        Generate random Secret Santa pairings for an event (admin only).
        Uses a derangement algorithm to ensure no one gets themselves.
        """
        # Check if requesting user is admin
        if not self.storage.is_user_admin(event_id, requesting_user_id):
            raise PermissionError("Only event admins can generate pairings")
        
        # Get all participants
        participants = self.storage.list_event_participants(event_id)
        if len(participants) < 2:
            raise ValueError("At least 2 participants are required to generate pairings")
        
        # Extract user IDs
        user_ids = [p["user_id"] for p in participants]
        
        # Generate derangement (permutation where no element is in its original position)
        receivers = self._generate_derangement(user_ids)
        
        # Create pairings
        pairings_data = []
        for giver_id, receiver_id in zip(user_ids, receivers):
            pairings_data.append({
                "giver_id": giver_id,
                "receiver_id": receiver_id
            })
        
        # Store pairings (replaces existing ones)
        created_pairings = self.storage.create_pairings(event_id, pairings_data)
        
        # Return detailed pairings with names
        return self._enrich_pairings_with_names(created_pairings)
    
    def get_my_assignment(self, event_id: str, user_id: str) -> Optional[PairingAssignment]:
        """Get the Secret Santa assignment for a user."""
        # Check if user is in event
        if not self.storage.is_user_in_event(event_id, user_id):
            raise PermissionError("User is not a participant in this event")
        
        # Get pairing
        pairing = self.storage.get_pairing_for_giver(event_id, user_id)
        if not pairing:
            return None
        
        # Get receiver info
        receiver = self.storage.get_user_by_id(pairing["receiver_id"])
        if not receiver:
            return None
        
        return PairingAssignment(
            receiver_id=receiver["id"],
            receiver_name=receiver["name"]
        )
    
    def get_all_pairings(self, event_id: str, requesting_user_id: str) -> List[PairingDetail]:
        """Get all pairings for an event (admin only)."""
        # Check if requesting user is admin
        if not self.storage.is_user_admin(event_id, requesting_user_id):
            raise PermissionError("Only event admins can view all pairings")
        
        # Get pairings
        pairings = self.storage.list_event_pairings(event_id)
        
        return self._enrich_pairings_with_names(pairings)
    
    def _generate_derangement(self, items: List[str]) -> List[str]:
        """
        Generate a random derangement of items.
        A derangement is a permutation where no element appears in its original position.
        """
        if len(items) < 2:
            raise ValueError("Need at least 2 items for derangement")
        
        # Simple algorithm: shuffle until we get a valid derangement
        max_attempts = 1000
        for _ in range(max_attempts):
            shuffled = items.copy()
            random.shuffle(shuffled)
            
            # Check if it's a valid derangement
            if all(shuffled[i] != items[i] for i in range(len(items))):
                return shuffled
        
        # Fallback: use a guaranteed derangement algorithm
        # Rotate by 1 position (works for any n >= 2)
        return items[1:] + [items[0]]
    
    def _enrich_pairings_with_names(self, pairings: List[dict]) -> List[PairingDetail]:
        """Add user names to pairings."""
        enriched = []
        for pairing in pairings:
            giver = self.storage.get_user_by_id(pairing["giver_id"])
            receiver = self.storage.get_user_by_id(pairing["receiver_id"])
            
            if giver and receiver:
                enriched.append(PairingDetail(
                    id=pairing["id"],
                    giver_id=giver["id"],
                    giver_name=giver["name"],
                    receiver_id=receiver["id"],
                    receiver_name=receiver["name"]
                ))
        
        return enriched
