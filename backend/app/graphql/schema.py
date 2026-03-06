import strawberry

from app.graphql.context import get_context
from app.graphql.mutations.cart_mutations import CartMutations
from app.graphql.mutations.order_mutations import OrderMutations
from app.graphql.mutations.product_mutations import ProductMutations
from app.graphql.mutations.review_mutations import ReviewMutations
from app.graphql.mutations.vendor_mutations import VendorMutations
from app.graphql.mutations.wishlist_mutations import WishlistMutations
from app.graphql.queries.cart_queries import CartQueries
from app.graphql.queries.category_queries import CategoryQueries
from app.graphql.queries.order_queries import OrderQueries
from app.graphql.queries.product_queries import ProductQueries
from app.graphql.queries.review_queries import ReviewQueries
from app.graphql.queries.search_queries import SearchQueries
from app.graphql.queries.user_queries import UserQueries
from app.graphql.queries.vendor_queries import VendorQueries
from app.graphql.queries.analytics_queries import AnalyticsQueries
from app.graphql.queries.wishlist_queries import WishlistQueries


@strawberry.type
class Query(
    UserQueries,
    CategoryQueries,
    ProductQueries,
    VendorQueries,
    OrderQueries,
    ReviewQueries,
    CartQueries,
    SearchQueries,
    AnalyticsQueries,
    WishlistQueries,
):
    pass


@strawberry.type
class Mutation(
    VendorMutations,
    ProductMutations,
    CartMutations,
    OrderMutations,
    ReviewMutations,
    WishlistMutations,
):
    pass


schema = strawberry.Schema(query=Query, mutation=Mutation)
