"""Abstract interfaces (contracts) for all application services.

Every service depends on these abstractions — never on concrete
implementations — following the Dependency Inversion Principle.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Callable

# Callback signatures used across layers
ProgressCallback = Callable[[str, int], None]  # (description, advance_by)
ErrorCallback = Callable[[str], None]          # (error_message,)


class IFileScanner(ABC):
    """Scans a directory and returns matching files."""

    @abstractmethod
    def scan(self, directory: Path) -> list[Path]:
        """Return a sorted, deduplicated list of files in *directory*."""


class IConverter(ABC):
    """Converts documents from one format to another."""

    @abstractmethod
    def convert(
        self,
        files: list[Path],
        on_progress: ProgressCallback | None = None,
        on_error: ErrorCallback | None = None,
    ) -> list[Path]:
        """Convert *files* and return paths of successfully converted outputs."""


class IPrinter(ABC):
    """Sends documents to a physical or virtual printer."""

    @abstractmethod
    def get_default_printer_name(self) -> str | None:
        """Return the name of the system default printer, or ``None``."""

    @abstractmethod
    def print_file(
        self,
        file_path: Path,
        printer_name: str,
        duplex_mode: int,
    ) -> bool:
        """Print a single file. Return ``True`` on success."""


class ILogger(ABC):
    """Application-level logging contract."""

    @abstractmethod
    def info(self, message: str) -> None: ...

    @abstractmethod
    def error(self, message: str) -> None: ...

    @abstractmethod
    def warning(self, message: str) -> None: ...
