import re
from datetime import datetime
from typing import Optional

import strawberry
from strawberry.types import Info

from app.graphql.context import Context
from app.graphql.scalars import PyObjectId
from app.graphql.types.product import ProductType, ProductVariantType
from app.models.category import Category
from app.models.product import Product, ProductStatus, ProductVariant
from app.models.vendor import Vendor


@strawberry.input
class ProductVariantInput:
    name: str
    sku: str = ""
    price: float = 0
    compare_at_price: Optional[float] = None
    stock: int = 0
    attributes: strawberry.scalars.JSON = strawberry.field(default_factory=dict)


@strawberry.input
class CreateProductInput:
    name: str
    description: str = ""
    short_description: str = ""
    category_id: PyObjectId = ""
    images: list[str] = strawberry.field(default_factory=list)
    price: float = 0
    compare_at_price: Optional[float] = None
    variants: list[ProductVariantInput] = strawberry.field(default_factory=list)
    stock: int = 0
    sku: str = ""
    tags: list[str] = strawberry.field(default_factory=list)


@strawberry.input
class UpdateProductInput:
    id: PyObjectId
    name: Optional[str] = None
    description: Optional[str] = None
    short_description: Optional[str] = None
    category_id: Optional[PyObjectId] = None
    images: Optional[list[str]] = None
    price: Optional[float] = None
    compare_at_price: Optional[float] = None
    variants: Optional[list[ProductVariantInput]] = None
    stock: Optional[int] = None
    sku: Optional[str] = None
    tags: Optional[list[str]] = None
    status: Optional[str] = None


def _to_type(p: Product, vendor_name: str, category_name: str) -> ProductType:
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
                name=v.name, sku=v.sku, price=v.price,
                compare_at_price=v.compare_at_price, stock=v.stock,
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
class ProductMutations:
    @strawberry.mutation
    async def create_product(self, info: Info[Context, None], input: CreateProductInput) -> ProductType:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")

        vendor = await Vendor.find_one({"user.$id": user.id})
        if not vendor:
            raise ValueError("Must be a vendor to create products")

        from bson import ObjectId
        slug = re.sub(r"[^a-z0-9]+", "-", input.name.lower()).strip("-")
        existing = await Product.find_one(Product.slug == slug)
        if existing:
            slug = f"{slug}-{str(vendor.id)[-4:]}"

        category = await Category.get(ObjectId(str(input.category_id)))

        product = Product(
            name=input.name,
            slug=slug,
            description=input.description,
            short_description=input.short_description,
            vendor=vendor,
            category_id=ObjectId(str(input.category_id)),
            images=input.images,
            price=input.price,
            compare_at_price=input.compare_at_price,
            variants=[
                ProductVariant(
                    name=v.name, sku=v.sku, price=v.price,
                    compare_at_price=v.compare_at_price, stock=v.stock,
                    attributes=v.attributes,
                )
                for v in input.variants
            ],
            stock=input.stock,
            sku=input.sku,
            tags=input.tags,
        )
        await product.insert()

        return _to_type(product, vendor.store_name, category.name if category else "")

    @strawberry.mutation
    async def update_product(self, info: Info[Context, None], input: UpdateProductInput) -> ProductType:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")

        from bson import ObjectId
        product = await Product.get(ObjectId(str(input.id)))
        if not product:
            raise ValueError("Product not found")

        vendor = await Vendor.get(product.vendor.ref.id)
        if not vendor or str(vendor.user.ref.id) != str(user.id):
            raise ValueError("Not authorized")

        if input.name is not None:
            product.name = input.name
        if input.description is not None:
            product.description = input.description
        if input.short_description is not None:
            product.short_description = input.short_description
        if input.category_id is not None:
            product.category_id = ObjectId(str(input.category_id))
        if input.images is not None:
            product.images = input.images
        if input.price is not None:
            product.price = input.price
        if input.compare_at_price is not None:
            product.compare_at_price = input.compare_at_price
        if input.variants is not None:
            product.variants = [
                ProductVariant(
                    name=v.name, sku=v.sku, price=v.price,
                    compare_at_price=v.compare_at_price, stock=v.stock,
                    attributes=v.attributes,
                )
                for v in input.variants
            ]
        if input.stock is not None:
            product.stock = input.stock
        if input.sku is not None:
            product.sku = input.sku
        if input.tags is not None:
            product.tags = input.tags
        if input.status is not None:
            product.status = ProductStatus(input.status)

        product.updated_at = datetime.utcnow()
        await product.save()

        category = await Category.get(product.category_id)
        return _to_type(product, vendor.store_name, category.name if category else "")

    @strawberry.mutation
    async def publish_product(self, info: Info[Context, None], id: PyObjectId) -> bool:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")
        from bson import ObjectId
        product = await Product.get(ObjectId(str(id)))
        if not product:
            return False
        vendor = await Vendor.get(product.vendor.ref.id)
        if not vendor or str(vendor.user.ref.id) != str(user.id):
            return False
        product.status = ProductStatus.PUBLISHED
        product.updated_at = datetime.utcnow()
        await product.save()
        return True

    @strawberry.mutation
    async def archive_product(self, info: Info[Context, None], id: PyObjectId) -> bool:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")
        from bson import ObjectId
        product = await Product.get(ObjectId(str(id)))
        if not product:
            return False
        vendor = await Vendor.get(product.vendor.ref.id)
        if not vendor or str(vendor.user.ref.id) != str(user.id):
            return False
        product.status = ProductStatus.ARCHIVED
        product.updated_at = datetime.utcnow()
        await product.save()
        return True
