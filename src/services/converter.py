"""Word-to-PDF conversion service.

Uses COM automation (Windows only) to open each Word document in
Microsoft Word and export it as PDF.  On non-Windows platforms the
service reports itself as unavailable via :pyattr:`is_available`.
"""

from __future__ import annotations

import sys
from pathlib import Path

from src.config.constants import WORD_PDF_EXPORT_FORMAT
from src.core.exceptions import PlatformError
from src.core.interfaces import ErrorCallback, IConverter, ILogger, ProgressCallback


class WordToPdfConverter(IConverter):
    """Converts ``.doc`` / ``.docx`` files to PDF through MS Word COM."""

    def __init__(self, logger: ILogger) -> None:
        self._logger = logger
        self._win32com: object | None = None
        self._load_platform_deps()

    # ── Platform detection ────────────────────────────────────────────

    def _load_platform_deps(self) -> None:
        if sys.platform == "win32":
            try:
                import win32com.client  # type: ignore[import-untyped]

                self._win32com = win32com.client
            except ImportError:
                self._win32com = None

    @property
    def is_available(self) -> bool:
        """``True`` when COM automation can be used."""
        return self._win32com is not None

    # ── IConverter implementation ─────────────────────────────────────

    def convert(
        self,
        files: list[Path],
        on_progress: ProgressCallback | None = None,
        on_error: ErrorCallback | None = None,
    ) -> list[Path]:
        if not self.is_available:
            raise PlatformError(
                "pywin32 не установлен или платформа не Windows. "
                "Конвертация невозможна."
            )

        pdf_files: list[Path] = []
        word = None

        try:
            word = self._start_word(on_progress)
            pdf_files = self._convert_files(word, files, on_progress, on_error)
        except PlatformError:
            raise
        except Exception as exc:
            self._logger.error(f"Ошибка при работе с Word: {exc}")
            if on_error:
                on_error(f"Ошибка при работе с Word: {exc}")
        finally:
            self._quit_word(word)

        return pdf_files

    # ── Private helpers ───────────────────────────────────────────────

    def _start_word(self, on_progress: ProgressCallback | None) -> object:
        if on_progress:
            on_progress("Запуск Microsoft Word...", 0)

        try:
            word = self._win32com.Dispatch("Word.Application")  # type: ignore[union-attr]
        except Exception:
            word = self._win32com.gencache.EnsureDispatch(  # type: ignore[union-attr]
                "Word.Application",
            )

        word.Visible = False
        word.DisplayAlerts = False
        return word

    def _convert_files(
        self,
        word: object,
        files: list[Path],
        on_progress: ProgressCallback | None,
        on_error: ErrorCallback | None,
    ) -> list[Path]:
        pdf_files: list[Path] = []

        if on_progress:
            on_progress("Конвертация документов...", 0)

        for file_path in files:
            if on_progress:
                on_progress(f"Конвертация {file_path.name}", 0)

            converted = self._convert_single(word, file_path, on_error)
            if converted is not None:
                pdf_files.append(converted)

            if on_progress:
                on_progress("", 1)

        return pdf_files

    def _convert_single(
        self,
        word: object,
        file_path: Path,
        on_error: ErrorCallback | None,
    ) -> Path | None:
        output_path = file_path.with_suffix(".pdf")
        doc = None

        try:
            doc = word.Documents.Open(str(file_path.resolve()))  # type: ignore[attr-defined]
            doc.ExportAsFixedFormat(
                OutputFileName=str(output_path.resolve()),
                ExportFormat=WORD_PDF_EXPORT_FORMAT,
            )
            self._logger.info(f"Успешно сконвертирован: {file_path.name}")
            return output_path
        except Exception as exc:
            self._logger.error(f"Ошибка конвертации {file_path.name}: {exc}")
            if on_error:
                on_error(f"Не удалось конвертировать {file_path.name}: {exc}")
            return None
        finally:
            if doc:
                doc.Close(SaveChanges=0)

    @staticmethod
    def _quit_word(word: object | None) -> None:
        if word:
            try:
                word.Quit()  # type: ignore[attr-defined]
            except Exception:
                pass
