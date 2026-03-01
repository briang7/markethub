from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document, PydanticObjectId
from pydantic import BaseModel, Field


class OrderStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class OrderItem(BaseModel):
    product_id: PydanticObjectId
    product_name: str
    product_image: str = ""
    variant_name: str = ""
    vendor_id: PydanticObjectId
    quantity: int
    price: float
    total: float


class ShippingAddress(BaseModel):
    first_name: str
    last_name: str
    street: str
    city: str
    state: str
    zip_code: str
    country: str = "US"
    phone: str = ""


class Order(Document):
    user_id: PydanticObjectId
    order_number: str
    items: list[OrderItem] = Field(default_factory=list)
    subtotal: float = 0.0
    shipping_cost: float = 0.0
    tax: float = 0.0
    total: float = 0.0
    status: OrderStatus = OrderStatus.PENDING
    shipping_address: Optional[ShippingAddress] = None
    tracking_number: str = ""
    stripe_payment_intent_id: str = ""
    notes: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "orders"
        indexes = ["user_id", "order_number", "status"]
