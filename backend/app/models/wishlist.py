from datetime import datetime

from beanie import Document, PydanticObjectId
from pydantic import Field


class Wishlist(Document):
    user_id: PydanticObjectId
    product_ids: list[PydanticObjectId] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "wishlists"
        indexes = ["user_id"]
