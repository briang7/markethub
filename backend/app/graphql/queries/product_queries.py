from base64 import b64decode, b64encode
from typing import Optional

import strawberry
from bson import ObjectId

from app.graphql.scalars import PyObjectId
from app.graphql.types.product import (
    PageInfo,
    ProductConnection,
    ProductEdge,
    ProductType,
    ProductVariantType,
)
from app.models.category import Category
from app.models.product import Product, ProductStatus
from app.models.vendor import Vendor


def _product_to_type(p: Product, vendor_name: str, category_name: str) -> ProductType:
    return ProductType(
        id=str(p.id),
        name=p.name,
        slug=p.slug,
        description=p.description,
        short_description=p.short_description,
        vendor_id=str(p.vendor.ref.id),
        vendor_name=vendor_name,
        category_id=str(p.category_id),
        category_name=category_name,
        images=p.images,
        price=p.price,
        compare_at_price=p.compare_at_price,
        variants=[
            ProductVariantType(
                name=v.name,
                sku=v.sku,
                price=v.price,
                compare_at_price=v.compare_at_price,
                stock=v.stock,
                attributes=v.attributes,
            )
            for v in p.variants
        ],
        stock=p.stock,
        sku=p.sku,
        tags=p.tags,
        status=p.status.value,
        rating=p.rating,
        review_count=p.review_count,
        is_featured=p.is_featured,
        created_at=p.created_at,
        updated_at=p.updated_at,
    )


@strawberry.type
class ProductQueries:
    @strawberry.field
    async def products(
        self,
        first: int = 20,
        after: Optional[str] = None,
        category_id: Optional[PyObjectId] = None,
        vendor_id: Optional[PyObjectId] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        min_rating: Optional[float] = None,
        in_stock: Optional[bool] = None,
        is_featured: Optional[bool] = None,
        sort_by: Optional[str] = "created_at",
        sort_order: Optional[str] = "desc",
        search: Optional[str] = None,
    ) -> ProductConnection:
        query: dict = {"status": ProductStatus.PUBLISHED.value}

        if category_id:
            # Include child categories so filtering by a parent works
            cat_oid = ObjectId(str(category_id))
            children = await Category.find(
                Category.parent_id == cat_oid
            ).to_list()
            if children:
                cat_ids = [cat_oid] + [c.id for c in children]
                query["category_id"] = {"$in": cat_ids}
            else:
                query["category_id"] = cat_oid
        if vendor_id:
            query["vendor.$id"] = ObjectId(str(vendor_id))
        if min_price is not None:
            query.setdefault("price", {})["$gte"] = min_price
        if max_price is not None:
            query.setdefault("price", {})["$lte"] = max_price
        if min_rating is not None:
            query["rating"] = {"$gte": min_rating}
        if in_stock:
            query["stock"] = {"$gt": 0}
        if is_featured:
            query["is_featured"] = True

        if search:
            query["$text"] = {"$search": search}

        if after:
            cursor_id = b64decode(after).decode()
            query["_id"] = {"$gt": ObjectId(cursor_id)}

        sort_dir = -1 if sort_order == "desc" else 1
        sort_field = sort_by if sort_by in ("price", "rating", "created_at", "name") else "created_at"

        total = await Product.find(query).count()
        products = await Product.find(query).sort([(sort_field, sort_dir)]).limit(first + 1).to_list()

        has_next = len(products) > first
        if has_next:
            products = products[:first]

        # Batch resolve vendor and category names
        vendor_ids = {p.vendor.ref.id for p in products}
        category_ids = {p.category_id for p in products}
        vendors = {v.id: v.store_name for v in await Vendor.find({"_id": {"$in": list(vendor_ids)}}).to_list()}
        categories = {c.id: c.name for c in await Category.find({"_id": {"$in": list(category_ids)}}).to_list()}

        edges = [
            ProductEdge(
                node=_product_to_type(p, vendors.get(p.vendor.ref.id, ""), categories.get(p.category_id, "")),
                cursor=b64encode(str(p.id).encode()).decode(),
            )
            for p in products
        ]

        return ProductConnection(
            edges=edges,
            page_info=PageInfo(
                has_next_page=has_next,
                end_cursor=edges[-1].cursor if edges else None,
            ),
            total_count=total,
        )

    @strawberry.field
    async def product(self, slug: str) -> ProductType | None:
        p = await Product.find_one(Product.slug == slug, Product.status == ProductStatus.PUBLISHED)
        if not p:
            return None
        vendor = await Vendor.get(p.vendor.ref.id)
        category = await Category.get(p.category_id)
        return _product_to_type(p, vendor.store_name if vendor else "", category.name if category else "")

    @strawberry.field
    async def featured_products(self, limit: int = 8) -> list[ProductType]:
        products = await Product.find(
            Product.status == ProductStatus.PUBLISHED, Product.is_featured == True
        ).sort("-created_at").limit(limit).to_list()

        vendor_ids = {p.vendor.ref.id for p in products}
        category_ids = {p.category_id for p in products}
        vendors = {v.id: v.store_name for v in await Vendor.find({"_id": {"$in": list(vendor_ids)}}).to_list()}
        categories = {c.id: c.name for c in await Category.find({"_id": {"$in": list(category_ids)}}).to_list()}

        return [
            _product_to_type(p, vendors.get(p.vendor.ref.id, ""), categories.get(p.category_id, ""))
            for p in products
        ]
