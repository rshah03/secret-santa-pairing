"""Dependency injection for FastAPI routes."""

from typing import Annotated
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.storage.facade import StorageFacade
from app.storage.in_memory import InMemoryStorage
from app.services.auth_service import AuthService
from app.services.event_service import EventService
from app.services.pairing_service import PairingService
from app.services.wishlist_service import WishListService
from app.core.security import decode_access_token
from app.models.user import UserResponse


# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# Storage singleton
# TO SWITCH TO A DIFFERENT STORAGE BACKEND:
# 1. Create a new class that implements StorageFacade (e.g., SQLAlchemyStorage)
# 2. Replace InMemoryStorage() below with your new implementation
# 3. That's it! No other changes needed.
_storage_instance: StorageFacade = InMemoryStorage()


def get_storage() -> StorageFacade:
    """Get the storage instance."""
    return _storage_instance


def get_auth_service(storage: Annotated[StorageFacade, Depends(get_storage)]) -> AuthService:
    """Get the authentication service."""
    return AuthService(storage)


def get_event_service(storage: Annotated[StorageFacade, Depends(get_storage)]) -> EventService:
    """Get the event service."""
    return EventService(storage)


def get_pairing_service(storage: Annotated[StorageFacade, Depends(get_storage)]) -> PairingService:
    """Get the pairing service."""
    return PairingService(storage)


def get_wishlist_service(storage: Annotated[StorageFacade, Depends(get_storage)]) -> WishListService:
    """Get the wishlist service."""
    return WishListService(storage)


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)]
) -> UserResponse:
    """Get the current authenticated user from JWT token."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception
    
    user = auth_service.get_user_by_id(user_id)
    if user is None:
        raise credentials_exception
    
    return user
