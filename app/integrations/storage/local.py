from __future__ import annotations

from pathlib import Path
from typing import override

import aiofiles

from app.core.config import settings
from app.core.exceptions import StorageError
from app.integrations.storage.base import StorageBackend


class LocalStorage(StorageBackend):
    def __init__(self) -> None:
        self.base_dir = Path(settings.UPLOAD_DIR)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    @override
    async def save(self, content: bytes, path: str, content_type: str) -> str:
        full_path = self.base_dir / path
        full_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            async with aiofiles.open(full_path, "wb") as f:
                await f.write(content)
        except OSError as exc:
            raise StorageError(f"Failed to write file: {exc}") from exc

        return f"/uploads/{path}"

    async def delete(self, path: str) -> None:
        full_path = self.base_dir / path
        try:
            if full_path.exists():
                full_path.unlink()
        except OSError as exc:
            raise StorageError(f"Failed to delete file: {exc}") from exc

    async def get_url(self, path: str) -> str:
        return f"/uploads/{path}"
