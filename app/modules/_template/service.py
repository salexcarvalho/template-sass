"""
Module: {{MODULE_NAME}}
Service — business logic. Depends only on repositories and other services.
"""
from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession


# class MyEntityService:
#     def __init__(self, session: AsyncSession) -> None:
#         self.session = session
#         from app.modules.{{module}}.repository import MyEntityRepository
#         self.repo = MyEntityRepository(session)
