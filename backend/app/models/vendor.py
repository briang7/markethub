from datetime import datetime
from enum import Enum

from beanie import Document, Link
from pydantic import Field

from app.models.user import User


class VendorStatus(str, Enum):
    PENDING = "pending"
    ACTIVE = "active"
    SUSPENDED = "suspended"


class Vendor(Document):
    user: Link[User]
    store_name: str
    slug: str
    description: str = ""
    logo: str = ""
    banner: str = ""
    status: VendorStatus = VendorStatus.ACTIVE
    rating: float = 0.0
    total_sales: int = 0
    total_revenue: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "vendors"
        indexes = ["slug", "user.$id"]
