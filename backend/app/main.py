from contextlib import asynccontextmanager

from beanie import init_beanie
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from strawberry.fastapi import GraphQLRouter

from app.api.auth import router as auth_router
from app.api.health import router as health_router
from app.api.payments import router as payments_router
from app.api.webhooks import router as webhooks_router
from app.config import settings
from app.graphql.context import get_context
from app.graphql.schema import schema
from app.models.category import Category
from app.models.order import Order
from app.models.product import Product
from app.models.review import Review
from app.models.user import User
from app.models.vendor import Vendor
from app.models.wishlist import Wishlist


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = AsyncIOMotorClient(settings.mongodb_url)
    db = client[settings.mongodb_db]
    await init_beanie(
        database=db,
        document_models=[User, Vendor, Category, Product, Order, Review, Wishlist],
    )
    app.state.db = db
    app.state.mongo_client = client
    yield
    client.close()


app = FastAPI(title="MarketHub API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# REST routes
app.include_router(health_router)
app.include_router(auth_router)
app.include_router(payments_router)
app.include_router(webhooks_router)

# GraphQL
graphql_app = GraphQLRouter(schema, context_getter=get_context)
app.include_router(graphql_app, prefix="/graphql")
