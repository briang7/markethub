import strawberry
from strawberry.types import Info

from app.graphql.context import Context
from app.graphql.types.user import MeType


@strawberry.type
class UserQueries:
    @strawberry.field
    async def me(self, info: Info[Context, None]) -> MeType | None:
        user = info.context.user
        if not user:
            return None
        return MeType(
            id=str(user.id),
            email=user.email,
            first_name=user.first_name,
            last_name=user.last_name,
            role=user.role.value,
            avatar=user.avatar,
            phone=user.phone,
        )
