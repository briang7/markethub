from datetime import datetime
from typing import NewType

import strawberry
from bson import ObjectId


PyObjectId = strawberry.scalar(
    NewType("PyObjectId", str),
    serialize=lambda v: str(v),
    parse_value=lambda v: ObjectId(v) if ObjectId.is_valid(v) else v,
    description="MongoDB ObjectId scalar",
)

DateTime = strawberry.scalar(
    NewType("DateTime", str),
    serialize=lambda v: v.isoformat() if isinstance(v, datetime) else str(v),
    parse_value=lambda v: datetime.fromisoformat(v),
    description="ISO 8601 datetime scalar",
)
