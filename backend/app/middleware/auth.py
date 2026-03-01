from typing import Optional

from starlette.requests import Request

from app.models.user import User
from app.services.auth import get_user_from_token


async def get_current_user(request: Request) -> Optional[User]:
    auth_header = request.headers.get("authorization", "")
    if not auth_header.startswith("Bearer "):
        return None
    token = auth_header[7:]
    return await get_user_from_token(token)
