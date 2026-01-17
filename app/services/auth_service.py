"""Authentication service."""

from typing import Optional
from datetime import timedelta

from app.storage.facade import StorageFacade
from app.models.user import UserCreate, UserInDB, UserResponse, Token
from app.core.security import get_password_hash, verify_password, create_access_token
from app.core.config import settings


class AuthService:
    """Service for user authentication and registration."""
    
    def __init__(self, storage: StorageFacade):
        self.storage = storage
    
    def register_user(self, user_data: UserCreate) -> UserResponse:
        """Register a new user."""
        # Check if user already exists
        existing_user = self.storage.get_user_by_email(user_data.email)
        if existing_user:
            raise ValueError("User with this email already exists")
        
        # Hash password and create user
        password_hash = get_password_hash(user_data.password)
        user_dict = {
            "name": user_data.name,
            "email": user_data.email,
            "password_hash": password_hash
        }
        
        created_user = self.storage.create_user(user_dict)
        return UserResponse(**created_user)
    
    def authenticate_user(self, email: str, password: str) -> Optional[UserInDB]:
        """Authenticate a user by email and password."""
        user = self.storage.get_user_by_email(email)
        if not user:
            return None
        
        if not verify_password(password, user["password_hash"]):
            return None
        
        return UserInDB(**user)
    
    def create_token(self, user_id: str) -> Token:
        """Create an access token for a user."""
        access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
        access_token = create_access_token(
            data={"sub": user_id},
            expires_delta=access_token_expires
        )
        return Token(access_token=access_token)
    
    def get_user_by_id(self, user_id: str) -> Optional[UserResponse]:
        """Get a user by ID."""
        user = self.storage.get_user_by_id(user_id)
        if user:
            return UserResponse(**user)
        return None
