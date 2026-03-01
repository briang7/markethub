from datetime import datetime

from beanie import Document, PydanticObjectId
from pydantic import Field


class Review(Document):
    user_id: PydanticObjectId
    user_name: str
    product_id: PydanticObjectId
    order_id: PydanticObjectId
    rating: int = Field(ge=1, le=5)
    title: str = ""
    comment: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "reviews"
        indexes = ["product_id", "user_id"]
