"""
Abstract base class for all storage backends.

Every backend must implement save_result() and load_results().
Additional query helpers are optional but recommended.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from core.models import ProblemResult


class StorageBackend(ABC):
    """Interface that all storage backends must satisfy."""

    @abstractmethod
    def save_result(self, result: ProblemResult) -> None:
        """Persist a single ProblemResult."""

    @abstractmethod
    def save_results(self, results: list[ProblemResult]) -> None:
        """Persist a batch of ProblemResult objects (may be more efficient)."""

    @abstractmethod
    def load_results(
        self,
        agent: Optional[str] = None,
        topic: Optional[str] = None,
        difficulty: Optional[str] = None,
    ) -> list[ProblemResult]:
        """
        Load stored results, optionally filtered by agent, topic, or difficulty.
        Returns an empty list if no results match.
        """

    @abstractmethod
    def clear(self) -> None:
        """Delete all stored results."""
