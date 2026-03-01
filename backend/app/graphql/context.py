from typing import Optional

from starlette.requests import Request
from strawberry.fastapi import BaseContext

from app.middleware.auth import get_current_user
from app.models.user import User


class Context(BaseContext):
    def __init__(self, user: Optional[User] = None):
        super().__init__()
        self.user = user


async def get_context(request: Request) -> Context:
    user = await get_current_user(request)
    return Context(user=user)
