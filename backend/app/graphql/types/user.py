import strawberry

from app.graphql.scalars import DateTime, PyObjectId


@strawberry.type
class UserType:
    id: PyObjectId
    email: str
    first_name: str
    last_name: str
    role: str
    avatar: str
    phone: str
    is_active: bool
    created_at: DateTime


@strawberry.type
class MeType:
    id: PyObjectId
    email: str
    first_name: str
    last_name: str
    role: str
    avatar: str
    phone: str
