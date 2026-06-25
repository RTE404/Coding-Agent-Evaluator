"""
Abstract base class for all report generators.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from core.models import AgentReport


class ReportGenerator(ABC):
    """Every report format must implement generate()."""

    @abstractmethod
    def generate(self, report: AgentReport) -> str:
        """Render the AgentReport as a string in the target format."""

    @property
    @abstractmethod
    def extension(self) -> str:
        """File extension for this format, e.g. 'md', 'json', 'txt'."""
