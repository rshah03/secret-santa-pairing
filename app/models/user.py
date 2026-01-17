"""User models."""

from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UserCreate(BaseModel):
    """Schema for creating a new user."""
    name: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class UserInDB(BaseModel):
    """User model as stored in database."""
    id: str
    name: str
    email: EmailStr
    password_hash: str
    created_at: str


class UserResponse(BaseModel):
    """User model for API responses (without password)."""
    id: str
    name: str
    email: EmailStr
    created_at: str


class Token(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Data stored in JWT token."""
    user_id: Optional[str] = None
