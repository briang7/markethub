import re
from datetime import datetime

import strawberry
from strawberry.types import Info

from app.graphql.context import Context
from app.graphql.types.vendor import VendorType
from app.models.user import UserRole
from app.models.vendor import Vendor


@strawberry.input
class CreateVendorInput:
    store_name: str
    description: str = ""


@strawberry.type
class VendorMutations:
    @strawberry.mutation
    async def create_vendor(self, info: Info[Context, None], input: CreateVendorInput) -> VendorType:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")

        slug = re.sub(r"[^a-z0-9]+", "-", input.store_name.lower()).strip("-")
        existing = await Vendor.find_one(Vendor.slug == slug)
        if existing:
            slug = f"{slug}-{str(user.id)[-4:]}"

        vendor = Vendor(
            user=user,
            store_name=input.store_name,
            slug=slug,
            description=input.description,
        )
        await vendor.insert()

        user.role = UserRole.SELLER
        user.updated_at = datetime.utcnow()
        await user.save()

        return VendorType(
            id=str(vendor.id),
            user_id=str(user.id),
            store_name=vendor.store_name,
            slug=vendor.slug,
            description=vendor.description,
            logo=vendor.logo,
            banner=vendor.banner,
            status=vendor.status.value,
            rating=vendor.rating,
            total_sales=vendor.total_sales,
            total_revenue=vendor.total_revenue,
            created_at=vendor.created_at,
        )

    @strawberry.mutation
    async def update_vendor(
        self,
        info: Info[Context, None],
        store_name: str | None = None,
        description: str | None = None,
        logo: str | None = None,
        banner: str | None = None,
    ) -> VendorType:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")

        vendor = await Vendor.find_one({"user.$id": user.id})
        if not vendor:
            raise ValueError("Vendor not found")

        if store_name is not None:
            vendor.store_name = store_name
        if description is not None:
            vendor.description = description
        if logo is not None:
            vendor.logo = logo
        if banner is not None:
            vendor.banner = banner
        vendor.updated_at = datetime.utcnow()
        await vendor.save()

        return VendorType(
            id=str(vendor.id),
            user_id=str(user.id),
            store_name=vendor.store_name,
            slug=vendor.slug,
            description=vendor.description,
            logo=vendor.logo,
            banner=vendor.banner,
            status=vendor.status.value,
            rating=vendor.rating,
            total_sales=vendor.total_sales,
            total_revenue=vendor.total_revenue,
            created_at=vendor.created_at,
        )
