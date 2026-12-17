"""Integration tests for auth endpoints (API + DB)."""

import pytest

from enums import UserRole
from tests.conftest import auth_headers, create_user


@pytest.mark.integration
@pytest.mark.asyncio
async def test_register_and_me_flow(client):
    resp = await client.post(
        "/api/auth/register",
        json={
            "name": "Test Client",
            "email": "newclient@example.com",
            "password": "password123",
            "role": "client",
        },
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["user"]["email"] == "newclient@example.com"
    assert body["user"]["role"] == "client"
    assert body["token"]["access_token"]

    me = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {body['token']['access_token']}"})
    assert me.status_code == 200
    assert me.json()["email"] == "newclient@example.com"


@pytest.mark.integration
@pytest.mark.asyncio
async def test_register_rejects_non_client_role(client):
    resp = await client.post(
        "/api/auth/register",
        json={
            "name": "Bad Admin",
            "email": "adminwannabe@example.com",
            "password": "password123",
            "role": "admin",
        },
    )
    assert resp.status_code == 400


@pytest.mark.integration
@pytest.mark.asyncio
async def test_login_success_and_invalid_password(client, db_session):
    await create_user(
        db_session,
        name="Login User",
        email="login@example.com",
        password="password123",
        role=UserRole.CLIENT,
    )

    ok = await client.post("/api/auth/login", json={"email": "login@example.com", "password": "password123"})
    assert ok.status_code == 200
    assert ok.json()["user"]["email"] == "login@example.com"

    bad = await client.post("/api/auth/login", json={"email": "login@example.com", "password": "wrongpass"})
    assert bad.status_code == 401


@pytest.mark.integration
@pytest.mark.asyncio
async def test_me_requires_auth(client):
    resp = await client.get("/api/auth/me")
    assert resp.status_code in (401, 403)
