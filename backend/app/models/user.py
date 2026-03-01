from datetime import datetime
from enum import Enum

from beanie import Document
from pydantic import BaseModel, EmailStr, Field


class UserRole(str, Enum):
    BUYER = "buyer"
    SELLER = "seller"
    ADMIN = "admin"


class Address(BaseModel):
    street: str = ""
    city: str = ""
    state: str = ""
    zip_code: str = ""
    country: str = "US"


class User(Document):
    email: EmailStr
    hashed_password: str
    first_name: str = ""
    last_name: str = ""
    role: UserRole = UserRole.BUYER
    avatar: str = ""
    phone: str = ""
    address: Address = Field(default_factory=Address)
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "users"
        indexes = ["email"]
