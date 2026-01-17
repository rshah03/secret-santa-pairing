"""Wishlist routes."""

from typing import Annotated, Optional
from fastapi import APIRouter, Depends, HTTPException, status

from app.models.wishlist import WishListCreate, WishListResponse, WishListPublicResponse
from app.models.user import UserResponse
from app.services.wishlist_service import WishListService
from app.core.dependencies import get_wishlist_service, get_current_user


router = APIRouter(tags=["Wishlists"])


@router.post("/events/{event_id}/wishlist", response_model=WishListResponse)
async def create_or_update_wishlist(
    event_id: str,
    wishlist_data: WishListCreate,
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    wishlist_service: Annotated[WishListService, Depends(get_wishlist_service)]
):
    """Create or update your wishlist for an event."""
    try:
        wishlist = wishlist_service.create_or_update_wishlist(
            event_id,
            current_user.id,
            wishlist_data
        )
        return wishlist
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


@router.get("/events/{event_id}/wishlist/me", response_model=WishListResponse)
async def get_my_wishlist(
    event_id: str,
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    wishlist_service: Annotated[WishListService, Depends(get_wishlist_service)]
):
    """Get your own wishlist for an event."""
    try:
        wishlist = wishlist_service.get_my_wishlist(event_id, current_user.id)
        if not wishlist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Wishlist not found"
            )
        return wishlist
    except PermissionError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )


@router.get("/wishlists/{share_token}", response_model=WishListPublicResponse)
async def get_wishlist_by_token(
    share_token: str,
    wishlist_service: Annotated[WishListService, Depends(get_wishlist_service)]
):
    """Get a wishlist by share token (public, no authentication required)."""
    wishlist = wishlist_service.get_wishlist_by_token(share_token)
    if not wishlist:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wishlist not found"
        )
    return wishlist


@router.get("/events/{event_id}/my-recipient-wishlist", response_model=WishListResponse)
async def get_recipient_wishlist(
    event_id: str,
    current_user: Annotated[UserResponse, Depends(get_current_user)],
    wishlist_service: Annotated[WishListService, Depends(get_wishlist_service)]
):
    """Get the wishlist of the person you are Secret Santa for."""
    try:
        wishlist = wishlist_service.get_recipient_wishlist(event_id, current_user.id)
        if not wishlist:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recipient has not created a wishlist yet"
            )
        return wishlist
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
