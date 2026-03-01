import strawberry
from bson import ObjectId
from strawberry.types import Info

from app.graphql.context import Context
from app.graphql.scalars import PyObjectId
from app.graphql.types.review import ReviewType
from app.models.product import Product
from app.models.review import Review


@strawberry.input
class CreateReviewInput:
    product_id: PyObjectId
    order_id: PyObjectId
    rating: int
    title: str = ""
    comment: str = ""


@strawberry.type
class ReviewMutations:
    @strawberry.mutation
    async def create_review(self, info: Info[Context, None], input: CreateReviewInput) -> ReviewType:
        user = info.context.user
        if not user:
            raise ValueError("Authentication required")

        existing = await Review.find_one(
            Review.user_id == user.id,
            Review.product_id == ObjectId(str(input.product_id)),
        )
        if existing:
            raise ValueError("You already reviewed this product")

        review = Review(
            user_id=user.id,
            user_name=f"{user.first_name} {user.last_name}".strip() or user.email.split("@")[0],
            product_id=ObjectId(str(input.product_id)),
            order_id=ObjectId(str(input.order_id)),
            rating=input.rating,
            title=input.title,
            comment=input.comment,
        )
        await review.insert()

        # Update product rating
        product = await Product.get(ObjectId(str(input.product_id)))
        if product:
            reviews = await Review.find(Review.product_id == product.id).to_list()
            product.review_count = len(reviews)
            product.rating = round(sum(r.rating for r in reviews) / len(reviews), 1)
            await product.save()

        return ReviewType(
            id=str(review.id),
            user_id=str(review.user_id),
            user_name=review.user_name,
            product_id=str(review.product_id),
            rating=review.rating,
            title=review.title,
            comment=review.comment,
            created_at=review.created_at,
        )
