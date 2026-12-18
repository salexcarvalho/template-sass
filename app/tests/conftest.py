from __future__ import annotations

import uuid
from collections.abc import AsyncGenerator

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import settings
from app.core.security import create_access_token, hash_password
from app.infrastructure.database import Base
from app.main import create_app
from app.models.organization import Organization
from app.models.user import User

# ── Test database engine ──────────────────────────────────────────────
TEST_DATABASE_URL = str(settings.DATABASE_URL).replace("/sass_db", "/sass_test")

test_engine = create_async_engine(TEST_DATABASE_URL, echo=False, poolclass=NullPool)
TestSessionLocal = async_sessionmaker(test_engine, expire_on_commit=False)


@pytest_asyncio.fixture(scope="session", loop_scope="session", autouse=True)
async def setup_db() -> AsyncGenerator[None, None]:
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db() -> AsyncGenerator[AsyncSession, None]:
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()


@pytest_asyncio.fixture
async def organization(db: AsyncSession) -> Organization:
    org = Organization(
        id=uuid.uuid4(),
        name="Test Organization",
        slug=f"test-org-{uuid.uuid4().hex[:8]}",
        is_active=True,
    )
    db.add(org)
    await db.flush()
    return org


@pytest_asyncio.fixture
async def admin_user(db: AsyncSession, organization: Organization) -> User:
    user = User(
        id=uuid.uuid4(),
        email=f"admin-{uuid.uuid4().hex[:6]}@test.com",
        hashed_password=hash_password("Admin123!"),
        full_name="Test Admin",
        status="active",
        is_superadmin=True,
        email_verified=True,
        organization_id=organization.id,
        tenant_id=organization.id,
        roles=[],
    )
    db.add(user)
    await db.flush()
    return user


@pytest.fixture
def admin_token(admin_user: User) -> str:
    return create_access_token(
        str(admin_user.id),
        {
            "tenant_id": str(admin_user.tenant_id),
            "organization_id": str(admin_user.organization_id),
            "roles": ["superadmin"],
            "permissions": [],
            "is_superadmin": True,
        },
    )


@pytest_asyncio.fixture
async def anon_client(db: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Unauthenticated client sharing the test session (no Authorization header)."""
    app = create_app()

    from app.core.dependencies import get_db

    async def override_db() -> AsyncGenerator[AsyncSession, None]:
        yield db

    app.dependency_overrides[get_db] = override_db

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def client(anon_client: AsyncClient, admin_token: str) -> AsyncClient:
    """Client authenticated as the superadmin test user."""
    anon_client.headers["Authorization"] = f"Bearer {admin_token}"
    return anon_client
