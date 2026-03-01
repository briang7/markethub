import json

import strawberry
from strawberry.types import Info

from app.graphql.context import Context
from app.graphql.scalars import PyObjectId
from app.graphql.types.cart import CartItemType, CartType
from app.services.cart import CartService


@strawberry.type
class CartMutations:
    @strawberry.mutation
    async def add_to_cart(
        self,
        info: Info[Context, None],
        product_id: PyObjectId,
        quantity: int = 1,
        variant_name: str = "",
    ) -> CartType:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")
        cart_service = CartService()
        return await cart_service.add_item(str(user.id), str(product_id), quantity, variant_name)

    @strawberry.mutation
    async def update_cart_quantity(
        self,
        info: Info[Context, None],
        product_id: PyObjectId,
        quantity: int,
        variant_name: str = "",
    ) -> CartType:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")
        cart_service = CartService()
        return await cart_service.update_quantity(str(user.id), str(product_id), quantity, variant_name)

    @strawberry.mutation
    async def remove_from_cart(
        self,
        info: Info[Context, None],
        product_id: PyObjectId,
        variant_name: str = "",
    ) -> CartType:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")
        cart_service = CartService()
        return await cart_service.remove_item(str(user.id), str(product_id), variant_name)

    @strawberry.mutation
    async def clear_cart(self, info: Info[Context, None]) -> bool:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")
        cart_service = CartService()
        await cart_service.clear(str(user.id))
        return True
