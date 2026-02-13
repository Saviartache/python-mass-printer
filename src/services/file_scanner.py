"""File-scanning service implementations.

Each scanner has a single responsibility: find files of one specific
type inside a given directory, returning a sorted, deduplicated list.
"""

from __future__ import annotations

from pathlib import Path

from src.config.constants import PDF_EXTENSIONS, WORD_EXTENSIONS
from src.core.interfaces import IFileScanner


class PdfFileScanner(IFileScanner):
    """Discovers PDF files in a directory."""

    def scan(self, directory: Path) -> list[Path]:
        files: list[Path] = []
        for pattern in PDF_EXTENSIONS:
            files.extend(directory.glob(pattern))
        return sorted(set(files))


class WordFileScanner(IFileScanner):
    """Discovers Word document files in a directory."""

    def scan(self, directory: Path) -> list[Path]:
        files: list[Path] = []
        for pattern in WORD_EXTENSIONS:
            files.extend(directory.glob(pattern))
        return sorted(set(files))
