from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime
from enum import Enum
import uuid

class UserStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    LOCKED = "LOCKED"
    SUSPENDED = "SUSPENDED"

class UserRole(str, Enum):
    SUPER_ADMIN = "SUPER_ADMIN"
    ADMIN = "ADMIN"
    SUPPORT = "SUPPORT"
    VIEWER = "VIEWER"

class User(SQLModel, table=True):
    __tablename__ = "users"
    __table_args__ = {"schema": "idam"}
    
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    email: str = Field(unique=True, index=True)
    username: str = Field(unique=True, index=True)
    hashed_password: str
    full_name: str
    role: UserRole = Field(default=UserRole.VIEWER)
    status: UserStatus = Field(default=UserStatus.ACTIVE)
    is_superuser: bool = Field(default=False)
    avatar_url: Optional[str] = None
    last_login_at: Optional[datetime] = None
    failed_login_attempts: int = Field(default=0)
    locked_until: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    created_by: Optional[uuid.UUID] = None
    updated_by: Optional[uuid.UUID] = None

class UserLogin(SQLModel):
    email: str = Field(min_length=1)
    password: str = Field(min_length=1)
    remember_me: bool = Field(default=False)

class UserResponse(SQLModel):
    id: uuid.UUID
    email: str
    username: str
    full_name: str
    role: UserRole
    status: UserStatus
    is_superuser: bool
    avatar_url: Optional[str]
    last_login_at: Optional[datetime]
    created_at: datetime

class Token(SQLModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse