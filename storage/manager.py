"""
StorageManager — selects the correct backend from config and exposes
a unified API to the rest of the framework.

Usage::

    manager = StorageManager()          # uses DEFAULT_STORAGE_BACKEND
    manager.save_results(results)
    all_results = manager.load_results()
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from config.settings import DEFAULT_STORAGE_BACKEND
from core.models import ProblemResult
from storage.base import StorageBackend
from utils.logger import logger


class StorageManager:
    def __init__(
        self,
        backend: str = DEFAULT_STORAGE_BACKEND,
        path: Optional[Path] = None,
    ) -> None:
        self._backend: StorageBackend = _build_backend(backend, path)
        logger.info("Storage backend: %s (%s)", backend, path or "default path")

    def save_results(self, results: list[ProblemResult]) -> None:
        self._backend.save_results(results)

    def load_results(
        self,
        agent: Optional[str] = None,
        topic: Optional[str] = None,
        difficulty: Optional[str] = None,
    ) -> list[ProblemResult]:
        return self._backend.load_results(agent=agent, topic=topic, difficulty=difficulty)

    def clear(self) -> None:
        self._backend.clear()


def _build_backend(name: str, path: Optional[Path]) -> StorageBackend:
    name = name.lower().strip()
    if name == "sqlite":
        from storage.sqlite_backend import SqliteBackend
        return SqliteBackend(path)
    elif name == "json":
        from storage.json_backend import JsonBackend
        return JsonBackend(path)
    else:
        logger.warning("Unknown storage backend '%s'. Falling back to JSON.", name)
        from storage.json_backend import JsonBackend
        return JsonBackend(path)
