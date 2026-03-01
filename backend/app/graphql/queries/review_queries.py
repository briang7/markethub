import strawberry
from bson import ObjectId

from app.graphql.scalars import PyObjectId
from app.graphql.types.review import ReviewType
from app.models.review import Review


@strawberry.type
class ReviewQueries:
    @strawberry.field
    async def product_reviews(self, product_id: PyObjectId) -> list[ReviewType]:
        reviews = await Review.find(
            Review.product_id == ObjectId(str(product_id))
        ).sort("-created_at").to_list()
        return [
            ReviewType(
                id=str(r.id),
                user_id=str(r.user_id),
                user_name=r.user_name,
                product_id=str(r.product_id),
                rating=r.rating,
                title=r.title,
                comment=r.comment,
                created_at=r.created_at,
            )
            for r in reviews
        ]
