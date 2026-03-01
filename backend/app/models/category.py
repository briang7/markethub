from datetime import datetime
from typing import Optional

from beanie import Document, PydanticObjectId
from pydantic import Field


class Category(Document):
    name: str
    slug: str
    description: str = ""
    icon: str = ""
    image: str = ""
    parent_id: Optional[PydanticObjectId] = None
    sort_order: int = 0
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "categories"
        indexes = ["slug", "parent_id"]
