#!/usr/bin/env python3
"""
seed_db.py — Seed the database with initial data.

Creates:
- First organization (tenant)
- Superadmin user
- Default roles and permissions
- Default subscription plans
"""

from __future__ import annotations

import asyncio
import os
import sys

# Ensure the project root is on sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import hash_password
from app.infrastructure.database import AsyncSessionLocal
from app.models.organization import Organization
from app.models.permission import Permission
from app.models.role import Role
from app.models.subscription_plan import SubscriptionPlan
from app.models.user import User

PERMISSIONS = [
    ("users:read", "users", "read"),
    ("users:write", "users", "write"),
    ("users:delete", "users", "delete"),
    ("notifications:read", "notifications", "read"),
    ("notifications:write", "notifications", "write"),
    ("billing:read", "billing", "read"),
    ("billing:write", "billing", "write"),
    ("ai:read", "ai", "read"),
    ("ai:write", "ai", "write"),
    ("files:read", "files", "read"),
    ("files:write", "files", "write"),
    ("files:delete", "files", "delete"),
    ("audit:read", "audit", "read"),
]

PLANS = [
    {
        "name": "Free",
        "slug": "free",
        "description": "Up to 3 users. Perfect for getting started.",
        "price": 0,
        "interval": "monthly",
        "trial_days": 0,
        "max_users": 3,
    },
    {
        "name": "Starter",
        "slug": "starter",
        "description": "Up to 10 users. For growing teams.",
        "price": 49.00,
        "interval": "monthly",
        "trial_days": 14,
        "max_users": 10,
    },
    {
        "name": "Pro",
        "slug": "pro",
        "description": "Unlimited users. Full feature access.",
        "price": 149.00,
        "interval": "monthly",
        "trial_days": 14,
        "max_users": None,
    },
]


async def seed(session: AsyncSession) -> None:
    print("==> Seeding permissions...")
    permission_objects = {}
    for name, resource, action in PERMISSIONS:
        p = Permission(name=name, resource=resource, action=action)
        session.add(p)
        permission_objects[name] = p
    await session.flush()

    print("==> Seeding roles...")
    admin_role = Role(
        name="admin",
        description="Organization administrator",
        is_system=True,
        tenant_id=None,  # type: ignore — will be set to org below
    )
    viewer_role = Role(
        name="viewer",
        description="Read-only access",
        is_system=True,
        tenant_id=None,  # type: ignore
    )

    print("==> Seeding subscription plans...")
    for plan_data in PLANS:
        plan = SubscriptionPlan(**plan_data)
        session.add(plan)

    print("==> Creating default organization...")
    org = Organization(
        name=settings.APP_NAME,
        slug=settings.APP_SLUG,
        is_active=True,
    )
    session.add(org)
    await session.flush()

    # Assign tenant_id to roles
    admin_role.tenant_id = org.id
    viewer_role.tenant_id = org.id
    for p in permission_objects.values():
        admin_role.permissions.append(p)
    session.add(admin_role)
    session.add(viewer_role)
    await session.flush()

    print("==> Creating superadmin user...")
    superadmin = User(
        email=settings.FIRST_SUPERUSER_EMAIL,
        hashed_password=hash_password(settings.FIRST_SUPERUSER_PASSWORD),
        full_name=settings.FIRST_SUPERUSER_NAME,
        status="active",
        is_superadmin=True,
        email_verified=True,
        organization_id=org.id,
        tenant_id=org.id,
    )
    session.add(superadmin)
    await session.flush()

    superadmin.roles.append(admin_role)
    await session.commit()
    print(f"==> Done! Superadmin: {settings.FIRST_SUPERUSER_EMAIL}")


async def main() -> None:
    async with AsyncSessionLocal() as session:
        await seed(session)


if __name__ == "__main__":
    asyncio.run(main())
