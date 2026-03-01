from typing import Optional

import strawberry

from app.graphql.scalars import DateTime, PyObjectId


@strawberry.type
class OrderItemType:
    product_id: PyObjectId
    product_name: str
    product_image: str
    variant_name: str
    vendor_id: PyObjectId
    quantity: int
    price: float
    total: float


@strawberry.type
class ShippingAddressType:
    first_name: str
    last_name: str
    street: str
    city: str
    state: str
    zip_code: str
    country: str
    phone: str


@strawberry.type
class OrderType:
    id: PyObjectId
    user_id: PyObjectId
    order_number: str
    items: list[OrderItemType]
    subtotal: float
    shipping_cost: float
    tax: float
    total: float
    status: str
    shipping_address: Optional[ShippingAddressType]
    tracking_number: str
    created_at: DateTime
    updated_at: DateTime
