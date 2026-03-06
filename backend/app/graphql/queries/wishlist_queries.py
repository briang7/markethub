import strawberry
from strawberry.types import Info

from app.graphql.context import Context
from app.graphql.queries.product_queries import _product_to_type
from app.graphql.types.product import ProductType
from app.models.category import Category
from app.models.product import Product
from app.models.vendor import Vendor
from app.models.wishlist import Wishlist


@strawberry.type
class WishlistQueries:
    @strawberry.field
    async def my_wishlist(self, info: Info[Context, None]) -> list[ProductType]:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")

        wishlist = await Wishlist.find_one(Wishlist.user_id == user.id)
        if not wishlist or not wishlist.product_ids:
            return []

        products = await Product.find(
            {"_id": {"$in": wishlist.product_ids}}
        ).to_list()

        if not products:
            return []

        # Batch resolve vendor and category names
        vendor_ids = {p.vendor.ref.id for p in products}
        category_ids = {p.category_id for p in products}
        vendors = {
            v.id: v.store_name
            for v in await Vendor.find({"_id": {"$in": list(vendor_ids)}}).to_list()
        }
        categories = {
            c.id: c.name
            for c in await Category.find({"_id": {"$in": list(category_ids)}}).to_list()
        }

        return [
            _product_to_type(
                p,
                vendors.get(p.vendor.ref.id, ""),
                categories.get(p.category_id, ""),
            )
            for p in products
        ]
