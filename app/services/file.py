from __future__ import annotations

import uuid
from uuid import UUID

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.enums import StorageBackend
from app.core.exceptions import ValidationError
from app.integrations.storage.base import StorageBackend as BaseStorageBackend
from app.models.uploaded_file import UploadedFile
from app.repositories.file import UploadedFileRepository


class FileService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = UploadedFileRepository(session)

    async def upload(
        self,
        tenant_id: UUID,
        user_id: UUID,
        file: UploadFile,
        resource_ref: str | None = None,
    ) -> UploadedFile:
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
        content = await file.read()

        if len(content) > max_bytes:
            raise ValidationError(f"File exceeds maximum size of {settings.MAX_UPLOAD_SIZE_MB} MB")

        backend = self._get_backend()
        stored_name = f"{tenant_id}/{uuid.uuid4()}_{file.filename}"
        url = await backend.save(
            content, stored_name, file.content_type or "application/octet-stream"
        )

        return await self.repo.create(
            tenant_id=tenant_id,
            original_name=file.filename or "upload",
            stored_name=stored_name,
            mime_type=file.content_type or "application/octet-stream",
            size_bytes=len(content),
            backend=settings.STORAGE_BACKEND,
            url=url,
            resource_ref=resource_ref,
            uploaded_by=user_id,
        )

    async def delete(self, file_id: UUID, tenant_id: UUID) -> None:
        record = await self.repo.get_or_raise(file_id)
        if record.tenant_id != tenant_id:
            from app.core.exceptions import AuthorizationError

            raise AuthorizationError()

        backend = self._get_backend()
        await backend.delete(record.stored_name)
        await self.repo.delete(record)

    def _get_backend(self) -> BaseStorageBackend:
        from app.integrations.storage.local import LocalStorage
        from app.integrations.storage.s3 import S3Storage

        if settings.STORAGE_BACKEND == StorageBackend.S3:
            return S3Storage()
        return LocalStorage()
