"""Base formatter class."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict

from codeaudit_ai.core.models import AnalysisResult


class BaseFormatter(ABC):
    """Base class for output formatters."""

    @abstractmethod
    def format(self, result: AnalysisResult) -> str:
        """Format analysis result as string."""
        pass

    @abstractmethod
    def format_to_file(self, result: AnalysisResult, output_path: Path) -> None:
        """Format and write to file."""
        pass
