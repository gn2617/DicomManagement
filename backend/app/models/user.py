import enum
from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel, Field


class UserRole(str, enum.Enum):
    admin = "admin"
    radiologist = "radiologist"
    technician = "technician"
    referring_physician = "referring_physician"
    viewer = "viewer"


class UserBase(SQLModel):
    username: str = Field(max_length=64, unique=True, index=True)
    email: str = Field(max_length=128, unique=True, index=True)
    role: UserRole = Field(default=UserRole.viewer)
    is_active: bool = Field(default=True)


class User(UserBase, table=True):
    __tablename__ = "users"

    id: Optional[int] = Field(default=None, primary_key=True)
    hashed_password: str = Field(max_length=256)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class UserCreate(UserBase):
    password: str


class UserRead(UserBase):
    id: int
    created_at: datetime
    updated_at: datetime


class UserUpdate(SQLModel):
    username: Optional[str] = None
    email: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None
    password: Optional[str] = None
