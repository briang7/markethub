from typing import Optional

import strawberry
from bson import ObjectId

from app.graphql.scalars import PyObjectId
from app.graphql.types.vendor import VendorType
from app.models.vendor import Vendor, VendorStatus


def _vendor_to_type(v: Vendor) -> VendorType:
    return VendorType(
        id=str(v.id),
        user_id=str(v.user.ref.id),
        store_name=v.store_name,
        slug=v.slug,
        description=v.description,
        logo=v.logo,
        banner=v.banner,
        status=v.status.value,
        rating=v.rating,
        total_sales=v.total_sales,
        total_revenue=v.total_revenue,
        created_at=v.created_at,
    )


@strawberry.type
class VendorQueries:
    @strawberry.field
    async def vendors(self) -> list[VendorType]:
        vendors = await Vendor.find(Vendor.status == VendorStatus.ACTIVE).to_list()
        return [_vendor_to_type(v) for v in vendors]

    @strawberry.field
    async def vendor(self, slug: str) -> VendorType | None:
        v = await Vendor.find_one(Vendor.slug == slug)
        return _vendor_to_type(v) if v else None

    @strawberry.field
    async def vendor_by_id(self, id: PyObjectId) -> VendorType | None:
        v = await Vendor.get(ObjectId(str(id)))
        return _vendor_to_type(v) if v else None
