import strawberry

from app.graphql.scalars import DateTime, PyObjectId


@strawberry.type
class VendorType:
    id: PyObjectId
    user_id: PyObjectId
    store_name: str
    slug: str
    description: str
    logo: str
    banner: str
    status: str
    rating: float
    total_sales: int
    total_revenue: float
    created_at: DateTime
