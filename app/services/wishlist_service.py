"""Wishlist management service."""

from typing import List, Optional

from app.storage.facade import StorageFacade
from app.models.wishlist import WishListCreate, WishListResponse, WishListPublicResponse
from app.core.security import generate_share_token


class WishListService:
    """Service for managing wishlists."""
    
    def __init__(self, storage: StorageFacade):
        self.storage = storage
    
    def create_or_update_wishlist(
        self,
        event_id: str,
        user_id: str,
        wishlist_data: WishListCreate
    ) -> WishListResponse:
        """Create or update a wishlist for a user in an event."""
        # Check if user is in event
        if not self.storage.is_user_in_event(event_id, user_id):
            raise PermissionError("User is not a participant in this event")
        
        # Get user info for name
        user = self.storage.get_user_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        # Check if wishlist exists
        existing_wishlist = self.storage.get_wishlist(event_id, user_id)
        
        # Prepare wishlist data
        items = [item.model_dump() for item in wishlist_data.items]
        wishlist_dict = {
            "event_id": event_id,
            "user_id": user_id,
            "items": items
        }
        
        # Generate share token if creating new wishlist
        if not existing_wishlist:
            wishlist_dict["share_token"] = generate_share_token()
        else:
            wishlist_dict["share_token"] = existing_wishlist["share_token"]
        
        # Create or update
        created_wishlist = self.storage.create_or_update_wishlist(wishlist_dict)
        
        return WishListResponse(
            **created_wishlist,
            user_name=user["name"]
        )
    
    def get_my_wishlist(self, event_id: str, user_id: str) -> Optional[WishListResponse]:
        """Get the wishlist for a user in an event."""
        # Check if user is in event
        if not self.storage.is_user_in_event(event_id, user_id):
            raise PermissionError("User is not a participant in this event")
        
        wishlist = self.storage.get_wishlist(event_id, user_id)
        if not wishlist:
            return None
        
        user = self.storage.get_user_by_id(user_id)
        return WishListResponse(
            **wishlist,
            user_name=user["name"] if user else "Unknown"
        )
    
    def get_wishlist_by_token(self, share_token: str) -> Optional[WishListPublicResponse]:
        """Get a wishlist by its share token (public access)."""
        wishlist = self.storage.get_wishlist_by_token(share_token)
        if not wishlist:
            return None
        
        user = self.storage.get_user_by_id(wishlist["user_id"])
        return WishListPublicResponse(
            user_name=user["name"] if user else "Unknown",
            items=wishlist["items"]
        )
    
    def get_recipient_wishlist(self, event_id: str, user_id: str) -> Optional[WishListResponse]:
        """Get the wishlist of the person the user is Secret Santa for."""
        # Check if user is in event
        if not self.storage.is_user_in_event(event_id, user_id):
            raise PermissionError("User is not a participant in this event")
        
        # Get the user's pairing
        pairing = self.storage.get_pairing_for_giver(event_id, user_id)
        if not pairing:
            raise ValueError("No Secret Santa assignment found. Pairings may not be generated yet.")
        
        # Get the receiver's wishlist
        receiver_id = pairing["receiver_id"]
        wishlist = self.storage.get_wishlist(event_id, receiver_id)
        if not wishlist:
            return None
        
        receiver = self.storage.get_user_by_id(receiver_id)
        return WishListResponse(
            **wishlist,
            user_name=receiver["name"] if receiver else "Unknown"
        )
