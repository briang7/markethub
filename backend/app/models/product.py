from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document, Link, PydanticObjectId
from pydantic import BaseModel, Field

from app.models.category import Category
from app.models.vendor import Vendor


class ProductStatus(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class ProductVariant(BaseModel):
    name: str
    sku: str = ""
    price: float
    compare_at_price: Optional[float] = None
    stock: int = 0
    attributes: dict[str, str] = Field(default_factory=dict)


class Product(Document):
    name: str
    slug: str
    description: str = ""
    short_description: str = ""
    vendor: Link[Vendor]
    category_id: PydanticObjectId
    images: list[str] = Field(default_factory=list)
    price: float
    compare_at_price: Optional[float] = None
    variants: list[ProductVariant] = Field(default_factory=list)
    stock: int = 0
    sku: str = ""
    tags: list[str] = Field(default_factory=list)
    status: ProductStatus = ProductStatus.DRAFT
    rating: float = 0.0
    review_count: int = 0
    is_featured: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "products"
        indexes = [
            "slug",
            "vendor.$id",
            "category_id",
            "status",
            "tags",
            [("name", "text"), ("description", "text"), ("tags", "text")],
        ]
