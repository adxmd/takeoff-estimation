from abc import ABC, abstractmethod
from pathlib import Path

from supabase import Client, create_client

from app.core.config import settings
from app.core.errors import AppError


class StorageService(ABC):
    @abstractmethod
    async def download_bytes(self, path: str) -> bytes:
        raise NotImplementedError

    @abstractmethod
    async def upload_bytes(self, path: str, data: bytes, content_type: str) -> str:
        raise NotImplementedError

    @abstractmethod
    async def delete_paths(self, paths: list[str]) -> None:
        raise NotImplementedError


class LocalStorageService(StorageService):
    def __init__(self, base_dir: str, bucket: str) -> None:
        self.root = Path(base_dir).resolve() / "storage" / bucket
        self.root.mkdir(parents=True, exist_ok=True)

    def _resolve(self, path: str) -> Path:
        relative = Path(path)
        if relative.is_absolute() or ".." in relative.parts:
            raise AppError(status_code=400, code="INVALID_PATH", message="Invalid storage path.")
        full = (self.root / relative).resolve()
        if not str(full).startswith(str(self.root)):
            raise AppError(status_code=400, code="INVALID_PATH", message="Invalid storage path.")
        return full

    async def download_bytes(self, path: str) -> bytes:
        full = self._resolve(path)
        if not full.exists() or not full.is_file():
            raise AppError(status_code=404, code="FILE_NOT_FOUND", message="Storage object not found.")
        return full.read_bytes()

    async def upload_bytes(self, path: str, data: bytes, content_type: str) -> str:
        del content_type
        full = self._resolve(path)
        full.parent.mkdir(parents=True, exist_ok=True)
        full.write_bytes(data)
        return path

    async def delete_paths(self, paths: list[str]) -> None:
        for path in paths:
            full = self._resolve(path)
            if full.exists() and full.is_file():
                full.unlink(missing_ok=True)

        # Prune empty directories opportunistically to keep local runtime tidy.
        for directory in sorted(self.root.rglob("*"), reverse=True):
            if directory.is_dir():
                try:
                    directory.rmdir()
                except OSError:
                    continue


class SupabaseStorageService(StorageService):
    def __init__(self, url: str, service_role_key: str, bucket: str) -> None:
        self.client: Client = create_client(url, service_role_key)
        self.bucket = bucket

    async def download_bytes(self, path: str) -> bytes:
        try:
            return self.client.storage.from_(self.bucket).download(path)
        except Exception as exc:  # noqa: BLE001
            raise AppError(status_code=404, code="FILE_NOT_FOUND", message="Storage object not found.") from exc

    async def upload_bytes(self, path: str, data: bytes, content_type: str) -> str:
        try:
            self.client.storage.from_(self.bucket).upload(
                path,
                data,
                {
                    "content-type": content_type,
                    # storage3 expects header-like values as strings.
                    "upsert": "true",
                },
            )
            return path
        except Exception as exc:  # noqa: BLE001
            raise AppError(
                status_code=500,
                code="STORAGE_UPLOAD_FAILED",
                message="Failed to upload file to storage.",
            ) from exc

    async def delete_paths(self, paths: list[str]) -> None:
        to_delete = [path for path in paths if path]
        if not to_delete:
            return

        try:
            self.client.storage.from_(self.bucket).remove(to_delete)
        except Exception as exc:  # noqa: BLE001
            raise AppError(
                status_code=500,
                code="STORAGE_DELETE_FAILED",
                message="Failed to delete files from storage.",
            ) from exc


_storage_singleton: StorageService | None = None


def get_storage_service() -> StorageService:
    global _storage_singleton
    if _storage_singleton is not None:
        return _storage_singleton

    if settings.supabase_url and settings.supabase_service_role_key:
        _storage_singleton = SupabaseStorageService(
            url=settings.supabase_url,
            service_role_key=settings.supabase_service_role_key,
            bucket=settings.supabase_bucket,
        )
    else:
        _storage_singleton = LocalStorageService(base_dir=settings.runtime_dir, bucket=settings.supabase_bucket)

    return _storage_singleton
