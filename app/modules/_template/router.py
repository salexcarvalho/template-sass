"""
Module: {{MODULE_NAME}}
Router — HTTP endpoints for this module.
Register this router in app/api/v1/router.py:

    from app.modules.{{module}}.router import router as {{module}}_router
    api_v1_router.include_router({{module}}_router, prefix="/{{module}}", tags=["{{MODULE_NAME}}"])
"""

from __future__ import annotations

from fastapi import APIRouter

router = APIRouter()


# @router.get("")
# async def list_entities():
#     ...
