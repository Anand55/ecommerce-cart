from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# Base schema with common fields
class TimestampSchema(BaseModel):
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

# User schemas
class UserBase(BaseModel):
    email: EmailStr
    name: str

class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    name: Optional[str] = None
    is_active: Optional[bool] = None

class User(UserBase, TimestampSchema):
    id: int
    is_active: bool
    
    class Config:
        from_attributes = True

class UserOut(BaseModel):
    id: int
    email: EmailStr
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: Optional[int] = None

# Additional schemas will be added here:
# - Cart schemas
# - CartItem schemas
# - Product schemas
# - Order schemas
# - OrderItem schemas

# Response schemas
class HealthResponse(BaseModel):
    status: str

class MessageResponse(BaseModel):
    message: str 