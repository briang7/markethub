import pytest


pytestmark = pytest.mark.asyncio


class TestRegister:
    async def test_register_success(self, client):
        resp = await client.post("/auth/register", json={
            "email": "newuser@example.com",
            "password": "StrongPass1!",
            "first_name": "New",
            "last_name": "User",
        })
        assert resp.status_code == 201
        data = resp.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    async def test_register_duplicate_email(self, client, test_user):
        resp = await client.post("/auth/register", json={
            "email": "buyer@test.com",
            "password": "AnotherPass1!",
            "first_name": "Dup",
            "last_name": "User",
        })
        assert resp.status_code == 400
        assert "already registered" in resp.json()["detail"].lower()


class TestLogin:
    async def test_login_success(self, client, test_user):
        resp = await client.post("/auth/login", json={
            "email": "buyer@test.com",
            "password": "TestPass123!",
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert "refresh_token" in data

    async def test_login_wrong_password(self, client, test_user):
        resp = await client.post("/auth/login", json={
            "email": "buyer@test.com",
            "password": "WrongPassword!",
        })
        assert resp.status_code == 401


class TestRefreshToken:
    async def test_refresh_token(self, client, test_user):
        login_resp = await client.post("/auth/login", json={
            "email": "buyer@test.com",
            "password": "TestPass123!",
        })
        refresh_token = login_resp.json()["refresh_token"]

        resp = await client.post("/auth/refresh", json={
            "refresh_token": refresh_token,
        })
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data

    async def test_refresh_with_invalid_token(self, client):
        resp = await client.post("/auth/refresh", json={
            "refresh_token": "invalid.token.here",
        })
        assert resp.status_code == 401


class TestProtectedRoute:
    async def test_me_without_token(self, client):
        resp = await client.post("/graphql", json={
            "query": "{ me { id email } }",
        })
        assert resp.status_code == 200
        assert resp.json()["data"]["me"] is None
