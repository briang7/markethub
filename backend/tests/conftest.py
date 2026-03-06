import os
import pytest
import asyncio
from unittest.mock import patch

from httpx import AsyncClient, ASGITransport
from beanie import init_beanie
from mongomock_motor import AsyncMongoMockClient
import fakeredis.aioredis

# Override settings before importing app modules
os.environ["MONGODB_URL"] = "mongodb://localhost:27017"
os.environ["MONGODB_DB"] = "markethub_test"
os.environ["REDIS_URL"] = "redis://localhost:6379/15"

from app.main import app
from app.models.user import User, UserRole
from app.models.vendor import Vendor
from app.models.product import Product, ProductStatus
from app.models.category import Category
from app.models.order import Order
from app.models.review import Review
from app.models.wishlist import Wishlist
from app.middleware.auth import hash_password, create_access_token


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


_fake_redis = None


async def get_fake_redis():
    global _fake_redis
    if _fake_redis is None:
        _fake_redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
    return _fake_redis


@pytest.fixture(autouse=True)
async def setup_db():
    client = AsyncMongoMockClient()
    db = client["markethub_test"]
    await init_beanie(
        database=db,
        document_models=[User, Vendor, Category, Product, Order, Review, Wishlist],
    )

    with patch("app.services.cart.CartService._get_redis", side_effect=get_fake_redis):
        yield

    for model in [Review, Order, Product, Vendor, Wishlist, User, Category]:
        await model.find_all().delete()

    global _fake_redis
    if _fake_redis is not None:
        await _fake_redis.flushall()


@pytest.fixture
async def client(setup_db):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def test_user(setup_db):
    user = User(
        email="buyer@test.com",
        hashed_password=hash_password("TestPass123!"),
        first_name="Test",
        last_name="Buyer",
        role=UserRole.BUYER,
    )
    await user.insert()
    return user


@pytest.fixture
async def auth_headers(test_user):
    token = create_access_token(str(test_user.id))
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def test_seller(setup_db):
    user = User(
        email="seller@test.com",
        hashed_password=hash_password("SellerPass123!"),
        first_name="Test",
        last_name="Seller",
        role=UserRole.SELLER,
    )
    await user.insert()
    return user


@pytest.fixture
async def test_vendor(test_seller):
    vendor = Vendor(
        user=test_seller,
        store_name="Test Store",
        slug="test-store",
        description="A test vendor store",
    )
    await vendor.insert()
    return vendor


@pytest.fixture
async def seller_headers(test_seller):
    token = create_access_token(str(test_seller.id))
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def test_category(setup_db):
    category = Category(
        name="Electronics",
        slug="electronics",
        description="Electronic devices and gadgets",
        icon="laptop",
        sort_order=1,
    )
    await category.insert()
    return category


@pytest.fixture
async def test_subcategory(test_category):
    sub = Category(
        name="Smartphones",
        slug="smartphones",
        description="Mobile phones",
        parent_id=test_category.id,
        sort_order=1,
    )
    await sub.insert()
    return sub


@pytest.fixture
async def test_product(test_vendor, test_category):
    product = Product(
        name="Test Widget",
        slug="test-widget",
        description="A fantastic test widget for all your testing needs",
        short_description="A test widget",
        vendor=test_vendor,
        category_id=test_category.id,
        images=["https://example.com/widget.jpg"],
        price=29.99,
        compare_at_price=39.99,
        stock=100,
        sku="TW-001",
        tags=["test", "widget", "electronics"],
        status=ProductStatus.PUBLISHED,
        is_featured=True,
        rating=4.5,
        review_count=10,
    )
    await product.insert()
    return product


@pytest.fixture
async def test_product_draft(test_vendor, test_category):
    product = Product(
        name="Draft Gadget",
        slug="draft-gadget",
        description="This product is still in draft",
        vendor=test_vendor,
        category_id=test_category.id,
        price=49.99,
        stock=50,
        status=ProductStatus.DRAFT,
    )
    await product.insert()
    return product
