import pytest
from unittest.mock import patch

import fakeredis.aioredis


pytestmark = pytest.mark.asyncio


async def _get_fake_redis():
    return fakeredis.aioredis.FakeRedis(decode_responses=True)


class TestCartMutations:
    async def test_add_to_cart(self, client, auth_headers, test_product):
        product_id = str(test_product.id)
        with patch("app.services.cart.CartService._get_redis", side_effect=_get_fake_redis):
            resp = await client.post("/graphql", json={
                "query": """
                    mutation($pid: PyObjectId!, $qty: Int!) {
                        addToCart(productId: $pid, quantity: $qty) {
                            items { productId productName price quantity }
                            subtotal itemCount
                        }
                    }
                """,
                "variables": {"pid": product_id, "qty": 2},
            }, headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "errors" not in data or data["errors"] is None
        cart = data["data"]["addToCart"]
        assert cart["itemCount"] == 2
        assert cart["items"][0]["productName"] == "Test Widget"

    async def test_add_to_cart_unauthenticated(self, client):
        resp = await client.post("/graphql", json={
            "query": 'mutation { addToCart(productId: "507f1f77bcf86cd799439011", quantity: 1) { itemCount } }',
        })
        assert resp.json().get("errors") is not None


class TestOrderMutations:
    async def test_create_order(self, client, auth_headers, test_product):
        product_id = str(test_product.id)
        fake_redis = fakeredis.aioredis.FakeRedis(decode_responses=True)

        async def get_redis():
            return fake_redis

        with patch("app.services.cart.CartService._get_redis", side_effect=get_redis):
            await client.post("/graphql", json={
                "query": "mutation($pid: PyObjectId!, $qty: Int!) { addToCart(productId: $pid, quantity: $qty) { itemCount } }",
                "variables": {"pid": product_id, "qty": 1},
            }, headers=auth_headers)

            resp = await client.post("/graphql", json={
                "query": """
                    mutation($addr: ShippingAddressInput!) {
                        createOrder(shippingAddress: $addr) {
                            id orderNumber items { productName quantity price total } subtotal shippingCost tax total status
                        }
                    }
                """,
                "variables": {"addr": {
                    "firstName": "Test", "lastName": "Buyer", "street": "123 Test St",
                    "city": "Testville", "state": "CA", "zipCode": "90210", "phone": "555-0100",
                }},
            }, headers=auth_headers)

        data = resp.json()
        assert "errors" not in data or data["errors"] is None
        order = data["data"]["createOrder"]
        assert order["orderNumber"].startswith("MH-")
        assert order["status"] == "pending"
        assert order["items"][0]["productName"] == "Test Widget"


class TestReviewMutations:
    async def test_create_review(self, client, auth_headers, test_user, test_product):
        from app.models.order import Order
        order = Order(user_id=test_user.id, order_number="MH-TEST0001", subtotal=29.99, total=29.99)
        await order.insert()

        resp = await client.post("/graphql", json={
            "query": """
                mutation($input: CreateReviewInput!) {
                    createReview(input: $input) { id userName rating title comment }
                }
            """,
            "variables": {"input": {
                "productId": str(test_product.id), "orderId": str(order.id),
                "rating": 5, "title": "Great!", "comment": "Best widget ever.",
            }},
        }, headers=auth_headers)
        data = resp.json()
        assert "errors" not in data or data["errors"] is None
        review = data["data"]["createReview"]
        assert review["rating"] == 5
        assert review["userName"] == "Test Buyer"


class TestVendorMutations:
    async def test_create_vendor(self, client, auth_headers):
        resp = await client.post("/graphql", json={
            "query": """
                mutation($input: CreateVendorInput!) {
                    createVendor(input: $input) { id storeName slug status }
                }
            """,
            "variables": {"input": {"storeName": "My Store", "description": "Selling stuff"}},
        }, headers=auth_headers)
        data = resp.json()
        assert "errors" not in data or data["errors"] is None
        vendor = data["data"]["createVendor"]
        assert vendor["storeName"] == "My Store"
        assert vendor["slug"] == "my-store"
        assert vendor["status"] == "active"


class TestProductMutations:
    async def test_create_product(self, client, seller_headers, test_vendor, test_category):
        resp = await client.post("/graphql", json={
            "query": """
                mutation($input: CreateProductInput!) {
                    createProduct(input: $input) { id name slug price stock status vendorName categoryName }
                }
            """,
            "variables": {"input": {
                "name": "New Product", "description": "A new product",
                "categoryId": str(test_category.id), "price": 59.99, "stock": 25, "tags": ["new"],
            }},
        }, headers=seller_headers)
        data = resp.json()
        assert "errors" not in data or data["errors"] is None
        product = data["data"]["createProduct"]
        assert product["name"] == "New Product"
        assert product["status"] == "draft"


class TestWishlistMutations:
    async def test_toggle_wishlist(self, client, auth_headers, test_product):
        pid = str(test_product.id)

        resp = await client.post("/graphql", json={
            "query": "mutation($pid: PyObjectId!) { toggleWishlist(productId: $pid) }",
            "variables": {"pid": pid},
        }, headers=auth_headers)
        assert resp.json()["data"]["toggleWishlist"] is True

        resp2 = await client.post("/graphql", json={
            "query": "mutation($pid: PyObjectId!) { toggleWishlist(productId: $pid) }",
            "variables": {"pid": pid},
        }, headers=auth_headers)
        assert resp2.json()["data"]["toggleWishlist"] is False
