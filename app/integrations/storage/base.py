from __future__ import annotations

from abc import ABC, abstractmethod


class StorageBackend(ABC):
    @abstractmethod
    async def save(self, content: bytes, path: str, content_type: str) -> str:
        """Save content and return public URL."""
        ...

    @abstractmethod
    async def delete(self, path: str) -> None:
        ...

    @abstractmethod
    async def get_url(self, path: str) -> str:
        ...
