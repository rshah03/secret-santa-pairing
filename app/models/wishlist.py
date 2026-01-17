"""Wishlist models."""

from pydantic import BaseModel
from typing import Optional, List


class WishListItemCreate(BaseModel):
    """Schema for a single wishlist item."""
    name: str
    description: Optional[str] = None
    url: Optional[str] = None


class WishListCreate(BaseModel):
    """Schema for creating/updating a wishlist."""
    items: List[WishListItemCreate]


class WishListResponse(BaseModel):
    """Wishlist model for API responses."""
    id: str
    event_id: str
    user_id: str
    user_name: str
    items: List[dict]
    share_token: str
    created_at: str


class WishListPublicResponse(BaseModel):
    """Public wishlist response (via share token)."""
    user_name: str
    items: List[dict]
