from typing import Optional

import strawberry

from app.graphql.scalars import DateTime, PyObjectId


@strawberry.type
class CategoryType:
    id: PyObjectId
    name: str
    slug: str
    description: str
    icon: str
    image: str
    parent_id: Optional[PyObjectId]
    sort_order: int
    is_active: bool
    created_at: DateTime


@strawberry.type
class CategoryTreeType:
    id: PyObjectId
    name: str
    slug: str
    icon: str
    image: str
    children: list["CategoryTreeType"]
