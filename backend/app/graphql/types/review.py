import strawberry

from app.graphql.scalars import DateTime, PyObjectId


@strawberry.type
class ReviewType:
    id: PyObjectId
    user_id: PyObjectId
    user_name: str
    product_id: PyObjectId
    rating: int
    title: str
    comment: str
    created_at: DateTime
