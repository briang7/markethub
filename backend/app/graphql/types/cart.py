from typing import Optional

import strawberry

from app.graphql.scalars import PyObjectId


@strawberry.type
class CartItemType:
    product_id: PyObjectId
    product_name: str
    product_image: str
    variant_name: str
    price: float
    quantity: int
    stock: int


@strawberry.type
class CartType:
    items: list[CartItemType]
    subtotal: float
    item_count: int
