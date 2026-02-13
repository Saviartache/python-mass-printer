"""Document processing pipeline orchestrator.

Coordinates scanning, optional conversion, and printing through
injected abstractions, keeping itself free of platform or UI details.
"""

from __future__ import annotations

from pathlib import Path

from src.config.constants import (
    CHUNK_SIZE,
    DEFAULT_DUPLEX_MODE,
    EXAM_DUPLEX_MODE,
    EXAM_KEYWORD,
    MODE_WORD_TO_PDF,
)
from src.core.interfaces import (
    ErrorCallback,
    IConverter,
    IFileScanner,
    ILogger,
    IPrinter,
    ProgressCallback,
)


class DocumentProcessor:
    """Orchestrates the scan -> convert -> print pipeline."""

    def __init__(
        self,
        scanner: IFileScanner,
        printer: IPrinter,
        logger: ILogger,
        converter: IConverter | None = None,
    ) -> None:
        self._scanner = scanner
        self._converter = converter
        self._printer = printer
        self._logger = logger

    # ── Public API ────────────────────────────────────────────────────

    def scan(self, input_dir: Path) -> list[Path]:
        """Delegate to the injected scanner."""
        return self._scanner.scan(input_dir)

    def process(
        self,
        files: list[Path],
        printer_name: str,
        mode: str,
        on_convert_progress: ProgressCallback | None = None,
        on_print_progress: ProgressCallback | None = None,
        on_error: ErrorCallback | None = None,
    ) -> None:
        """Run the full processing pipeline on *files*."""
        chunks = self._make_chunks(files)
        num_chunks = len(chunks)

        for chunk_idx, chunk in enumerate(chunks, start=1):
            packet_prefix = f"[Пакет {chunk_idx}/{num_chunks}]"
            pdf_files = self._prepare_pdfs(
                chunk, mode, on_convert_progress, on_error,
            )
            self._print_chunk(
                pdf_files, printer_name, packet_prefix, on_print_progress,
            )
            self._advance_skipped(
                chunk, pdf_files, mode, on_print_progress,
            )

    # ── Private helpers ───────────────────────────────────────────────

    @staticmethod
    def _make_chunks(files: list[Path]) -> list[list[Path]]:
        return [
            files[i : i + CHUNK_SIZE]
            for i in range(0, len(files), CHUNK_SIZE)
        ]

    def _prepare_pdfs(
        self,
        chunk: list[Path],
        mode: str,
        on_convert_progress: ProgressCallback | None,
        on_error: ErrorCallback | None,
    ) -> list[Path]:
        if mode == MODE_WORD_TO_PDF and self._converter:
            return self._converter.convert(
                chunk,
                on_progress=on_convert_progress,
                on_error=on_error,
            )
        return chunk

    def _print_chunk(
        self,
        pdf_files: list[Path],
        printer_name: str,
        packet_prefix: str,
        on_print_progress: ProgressCallback | None,
    ) -> None:
        if not pdf_files:
            return

        for pdf in pdf_files:
            duplex = self._get_duplex_mode(pdf)

            if on_print_progress:
                on_print_progress(
                    f"{packet_prefix} Печать: {pdf.name}", 0,
                )

            self._printer.print_file(pdf, printer_name, duplex)

            if on_print_progress:
                on_print_progress("", 1)

    @staticmethod
    def _advance_skipped(
        chunk: list[Path],
        pdf_files: list[Path],
        mode: str,
        on_print_progress: ProgressCallback | None,
    ) -> None:
        """Keep the progress bar accurate for conversion failures."""
        if not on_print_progress:
            return

        if mode == MODE_WORD_TO_PDF:
            skipped = len(chunk) - len(pdf_files)
            if skipped > 0:
                on_print_progress("", skipped)
        elif not pdf_files:
            on_print_progress("", len(chunk))

    @staticmethod
    def _get_duplex_mode(file_path: Path) -> int:
        if EXAM_KEYWORD in file_path.name:
            return EXAM_DUPLEX_MODE
        return DEFAULT_DUPLEX_MODE
