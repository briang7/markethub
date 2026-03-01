from datetime import datetime

import strawberry
from bson import ObjectId
from strawberry.types import Info

from app.graphql.context import Context
from app.graphql.scalars import PyObjectId
from app.models.wishlist import Wishlist


@strawberry.type
class WishlistMutations:
    @strawberry.mutation
    async def toggle_wishlist(self, info: Info[Context, None], product_id: PyObjectId) -> bool:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")

        wishlist = await Wishlist.find_one(Wishlist.user_id == user.id)
        pid = ObjectId(str(product_id))

        if not wishlist:
            wishlist = Wishlist(user_id=user.id, product_ids=[pid])
            await wishlist.insert()
            return True

        if pid in wishlist.product_ids:
            wishlist.product_ids.remove(pid)
            added = False
        else:
            wishlist.product_ids.append(pid)
            added = True

        wishlist.updated_at = datetime.utcnow()
        await wishlist.save()
        return added
