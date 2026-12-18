from __future__ import annotations

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_endpoint(client: AsyncClient) -> None:
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "database" in data
    assert "redis" in data


@pytest.mark.asyncio
async def test_get_me(client: AsyncClient) -> None:
    response = await client.get("/api/v1/users/me")
    assert response.status_code == 200
    data = response.json()
    assert "email" in data
    assert data["is_superadmin"] is True


@pytest.mark.asyncio
async def test_login() -> None:
    # Use a fresh unauthenticated client
    from httpx import ASGITransport
    from httpx import AsyncClient as FreshClient

    from app.main import create_app

    app = create_app()
    async with FreshClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post(
            "/api/v1/auth/login",
            json={"email": "nobody@example.com", "password": "wrongpass"},
        )
    assert response.status_code == 401
