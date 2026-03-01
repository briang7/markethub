from typing import Optional

import strawberry
from strawberry.types import Info

from app.graphql.context import Context
from app.graphql.scalars import PyObjectId
from app.graphql.types.order import OrderItemType, OrderType, ShippingAddressType
from app.models.order import Order


def _order_to_type(o: Order) -> OrderType:
    return OrderType(
        id=str(o.id),
        user_id=str(o.user_id),
        order_number=o.order_number,
        items=[
            OrderItemType(
                product_id=str(i.product_id),
                product_name=i.product_name,
                product_image=i.product_image,
                variant_name=i.variant_name,
                vendor_id=str(i.vendor_id),
                quantity=i.quantity,
                price=i.price,
                total=i.total,
            )
            for i in o.items
        ],
        subtotal=o.subtotal,
        shipping_cost=o.shipping_cost,
        tax=o.tax,
        total=o.total,
        status=o.status.value,
        shipping_address=ShippingAddressType(
            first_name=o.shipping_address.first_name,
            last_name=o.shipping_address.last_name,
            street=o.shipping_address.street,
            city=o.shipping_address.city,
            state=o.shipping_address.state,
            zip_code=o.shipping_address.zip_code,
            country=o.shipping_address.country,
            phone=o.shipping_address.phone,
        ) if o.shipping_address else None,
        tracking_number=o.tracking_number,
        created_at=o.created_at,
        updated_at=o.updated_at,
    )


@strawberry.type
class OrderQueries:
    @strawberry.field
    async def my_orders(self, info: Info[Context, None]) -> list[OrderType]:
        user = info.context.user
        if not user:
            return []
        orders = await Order.find(Order.user_id == user.id).sort("-created_at").to_list()
        return [_order_to_type(o) for o in orders]

    @strawberry.field
    async def order(self, info: Info[Context, None], order_number: str) -> OrderType | None:
        user = info.context.user
        if not user:
            return None
        o = await Order.find_one(Order.order_number == order_number, Order.user_id == user.id)
        return _order_to_type(o) if o else None

    @strawberry.field
    async def seller_orders(
        self,
        info: Info[Context, None],
        vendor_id: PyObjectId,
        status: Optional[str] = None,
    ) -> list[OrderType]:
        user = info.context.user
        if not user:
            return []
        from bson import ObjectId
        from app.models.vendor import Vendor
        vendor = await Vendor.get(ObjectId(str(vendor_id)))
        if not vendor or str(vendor.user.ref.id) != str(user.id):
            return []
        query = {"items.vendor_id": vendor.id}
        if status:
            query["status"] = status
        orders = await Order.find(query).sort("-created_at").to_list()
        return [_order_to_type(o) for o in orders]
