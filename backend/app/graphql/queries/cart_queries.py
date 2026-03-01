import strawberry
from strawberry.types import Info

from app.graphql.context import Context
from app.graphql.types.cart import CartType
from app.services.cart import CartService


@strawberry.type
class CartQueries:
    @strawberry.field
    async def cart(self, info: Info[Context, None]) -> CartType:
        user = info.context.user
        if not user:
            return CartType(items=[], subtotal=0, item_count=0)
        cart_service = CartService()
        return await cart_service.get_cart(str(user.id))
