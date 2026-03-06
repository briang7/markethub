import pytest


pytestmark = pytest.mark.asyncio


class TestProductQueries:
    async def test_products_query(self, client, test_product):
        resp = await client.post("/graphql", json={
            "query": """
                query {
                    products(first: 10) {
                        edges {
                            node { id name slug price stock status isFeatured vendorName categoryName }
                            cursor
                        }
                        pageInfo { hasNextPage endCursor }
                        totalCount
                    }
                }
            """,
        })
        assert resp.status_code == 200
        data = resp.json()["data"]["products"]
        assert data["totalCount"] >= 1
        node = data["edges"][0]["node"]
        assert node["name"] == "Test Widget"
        assert node["vendorName"] == "Test Store"
        assert node["categoryName"] == "Electronics"

    async def test_products_query_empty(self, client):
        resp = await client.post("/graphql", json={
            "query": "{ products(first: 10) { totalCount edges { node { id } } } }",
        })
        assert resp.status_code == 200
        assert resp.json()["data"]["products"]["totalCount"] == 0

    async def test_product_by_slug(self, client, test_product):
        resp = await client.post("/graphql", json={
            "query": 'query($s: String!) { product(slug: $s) { id name price compareAtPrice stock sku tags rating vendorName } }',
            "variables": {"s": "test-widget"},
        })
        assert resp.status_code == 200
        p = resp.json()["data"]["product"]
        assert p["name"] == "Test Widget"
        assert p["price"] == 29.99
        assert p["compareAtPrice"] == 39.99

    async def test_product_by_slug_not_found(self, client):
        resp = await client.post("/graphql", json={
            "query": '{ product(slug: "nope") { id } }',
        })
        assert resp.json()["data"]["product"] is None

    async def test_draft_not_visible(self, client, test_product_draft):
        resp = await client.post("/graphql", json={
            "query": '{ product(slug: "draft-gadget") { id } }',
        })
        assert resp.json()["data"]["product"] is None

    async def test_featured_products(self, client, test_product):
        resp = await client.post("/graphql", json={
            "query": "{ featuredProducts(limit: 10) { id name isFeatured } }",
        })
        assert resp.status_code == 200
        products = resp.json()["data"]["featuredProducts"]
        assert len(products) >= 1
        assert all(p["isFeatured"] for p in products)


class TestCategoryQueries:
    async def test_categories(self, client, test_category, test_subcategory):
        resp = await client.post("/graphql", json={
            "query": "{ categories { id name slug parentId } }",
        })
        cats = resp.json()["data"]["categories"]
        assert len(cats) >= 2
        slugs = [c["slug"] for c in cats]
        assert "electronics" in slugs
        assert "smartphones" in slugs

    async def test_category_tree(self, client, test_category, test_subcategory):
        resp = await client.post("/graphql", json={
            "query": "{ categoryTree { id name slug children { id name slug children { id } } } }",
        })
        tree = resp.json()["data"]["categoryTree"]
        electronics = next((t for t in tree if t["slug"] == "electronics"), None)
        assert electronics is not None
        assert len(electronics["children"]) >= 1
        assert electronics["children"][0]["slug"] == "smartphones"


class TestSearchQueries:
    async def test_search_suggestions(self, client, test_product):
        resp = await client.post("/graphql", json={
            "query": 'query($q: String!) { searchSuggestions(query: $q, limit: 5) { name slug price } }',
            "variables": {"q": "widget"},
        })
        assert resp.status_code == 200
        assert "data" in resp.json()


class TestUserQueries:
    async def test_me_authenticated(self, client, auth_headers):
        resp = await client.post("/graphql",
            json={"query": "{ me { id email firstName lastName role } }"},
            headers=auth_headers,
        )
        me = resp.json()["data"]["me"]
        assert me["email"] == "buyer@test.com"
        assert me["firstName"] == "Test"

    async def test_me_unauthenticated(self, client):
        resp = await client.post("/graphql", json={"query": "{ me { id } }"})
        assert resp.json()["data"]["me"] is None
