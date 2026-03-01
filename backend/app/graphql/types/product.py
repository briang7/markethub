from typing import Optional

import strawberry

from app.graphql.scalars import DateTime, PyObjectId


@strawberry.type
class ProductVariantType:
    name: str
    sku: str
    price: float
    compare_at_price: Optional[float]
    stock: int
    attributes: strawberry.scalars.JSON


@strawberry.type
class ProductType:
    id: PyObjectId
    name: str
    slug: str
    description: str
    short_description: str
    vendor_id: PyObjectId
    vendor_name: str
    category_id: PyObjectId
    category_name: str
    images: list[str]
    price: float
    compare_at_price: Optional[float]
    variants: list[ProductVariantType]
    stock: int
    sku: str
    tags: list[str]
    status: str
    rating: float
    review_count: int
    is_featured: bool
    created_at: DateTime
    updated_at: DateTime


@strawberry.type
class ProductEdge:
    node: ProductType
    cursor: str


@strawberry.type
class PageInfo:
    has_next_page: bool
    end_cursor: Optional[str]


@strawberry.type
class ProductConnection:
    edges: list[ProductEdge]
    page_info: PageInfo
    total_count: int
