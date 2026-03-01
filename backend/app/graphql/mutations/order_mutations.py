import random
import string
from datetime import datetime

import strawberry
from strawberry.types import Info

from app.graphql.context import Context
from app.graphql.types.order import OrderItemType, OrderType, ShippingAddressType
from app.models.order import Order, OrderItem, OrderStatus, ShippingAddress
from app.models.product import Product
from app.services.cart import CartService


@strawberry.input
class ShippingAddressInput:
    first_name: str
    last_name: str
    street: str
    city: str
    state: str
    zip_code: str
    country: str = "US"
    phone: str = ""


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
class OrderMutations:
    @strawberry.mutation
    async def create_order(
        self,
        info: Info[Context, None],
        shipping_address: ShippingAddressInput,
    ) -> OrderType:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")

        cart_service = CartService()
        cart = await cart_service.get_cart(str(user.id))
        if not cart.items:
            raise ValueError("Cart is empty")

        from bson import ObjectId
        order_items = []
        for item in cart.items:
            product = await Product.get(ObjectId(item.product_id))
            if not product:
                continue
            if product.stock < item.quantity:
                raise ValueError(f"Insufficient stock for {product.name}")
            order_items.append(
                OrderItem(
                    product_id=product.id,
                    product_name=product.name,
                    product_image=product.images[0] if product.images else "",
                    variant_name=item.variant_name,
                    vendor_id=product.vendor.ref.id,
                    quantity=item.quantity,
                    price=item.price,
                    total=item.price * item.quantity,
                )
            )

        subtotal = sum(i.total for i in order_items)
        shipping_cost = 9.99 if subtotal < 100 else 0
        tax = round(subtotal * 0.08, 2)
        total = round(subtotal + shipping_cost + tax, 2)

        order_number = "MH-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=8))

        order = Order(
            user_id=user.id,
            order_number=order_number,
            items=order_items,
            subtotal=subtotal,
            shipping_cost=shipping_cost,
            tax=tax,
            total=total,
            shipping_address=ShippingAddress(
                first_name=shipping_address.first_name,
                last_name=shipping_address.last_name,
                street=shipping_address.street,
                city=shipping_address.city,
                state=shipping_address.state,
                zip_code=shipping_address.zip_code,
                country=shipping_address.country,
                phone=shipping_address.phone,
            ),
        )
        await order.insert()

        # Decrement stock
        for item in order_items:
            product = await Product.get(item.product_id)
            if product:
                product.stock = max(0, product.stock - item.quantity)
                await product.save()

        # Clear cart
        await cart_service.clear(str(user.id))

        return _order_to_type(order)

    @strawberry.mutation
    async def update_order_status(
        self,
        info: Info[Context, None],
        order_id: str,
        status: str,
        tracking_number: str = "",
    ) -> OrderType:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")

        from bson import ObjectId
        order = await Order.get(ObjectId(order_id))
        if not order:
            raise ValueError("Order not found")

        order.status = OrderStatus(status)
        if tracking_number:
            order.tracking_number = tracking_number
        order.updated_at = datetime.utcnow()
        await order.save()
        return _order_to_type(order)
