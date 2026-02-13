"""Printing service implementations.

Two concrete strategies:
* :class:`WindowsPdfPrinter` — real printing via ``win32print`` / ``win32api``.
* :class:`MockPdfPrinter` — simulation for non-Windows platforms.

The factory function :func:`create_printer` picks the right one automatically.
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

from src.config.constants import (
    MOCK_PRINTER_NAME,
    PRINT_DELAY_SECONDS,
    SIMULATION_DELAY_SECONDS,
)
from src.core.interfaces import ILogger, IPrinter


class WindowsPdfPrinter(IPrinter):
    """Sends PDFs to a physical printer on Windows."""

    def __init__(self, logger: ILogger) -> None:
        self._logger = logger
        self._win32print: object | None = None
        self._win32api: object | None = None
        self._load_platform_deps()

    def _load_platform_deps(self) -> None:
        if sys.platform == "win32":
            try:
                import win32api  # type: ignore[import-untyped]
                import win32print  # type: ignore[import-untyped]

                self._win32print = win32print
                self._win32api = win32api
            except ImportError:
                pass

    @property
    def is_available(self) -> bool:
        return self._win32print is not None and self._win32api is not None

    # ── IPrinter implementation ───────────────────────────────────────

    def get_default_printer_name(self) -> str | None:
        if not self.is_available:
            return None
        try:
            return self._win32print.GetDefaultPrinter()  # type: ignore[union-attr]
        except Exception:
            return None

    def print_file(
        self,
        file_path: Path,
        printer_name: str,
        duplex_mode: int,
    ) -> bool:
        if not self.is_available:
            return False

        wp = self._win32print  # type: ignore[assignment]
        wa = self._win32api  # type: ignore[assignment]

        try:
            original_default = wp.GetDefaultPrinter()
            if printer_name and printer_name != original_default:
                wp.SetDefaultPrinter(printer_name)

            current_printer = printer_name or original_default
            p_handle = self._open_printer(wp, current_printer)
            if p_handle is None:
                return False

            try:
                self._apply_duplex(wp, p_handle, duplex_mode)
                wa.ShellExecute(0, "print", str(file_path), None, ".", 0)
                time.sleep(PRINT_DELAY_SECONDS)
                self._logger.info(
                    f"Отправлен на печать: {file_path.name} "
                    f"(Принтер: {current_printer})",
                )
            finally:
                wp.ClosePrinter(p_handle)
                if printer_name and printer_name != original_default:
                    wp.SetDefaultPrinter(original_default)

            return True
        except Exception as exc:
            self._logger.error(f"Ошибка печати {file_path.name}: {exc}")
            return False

    # ── Private helpers ───────────────────────────────────────────────

    @staticmethod
    def _open_printer(wp: object, name: str) -> object | None:
        for access in ("PRINTER_ALL_ACCESS", "PRINTER_ACCESS_USE"):
            try:
                return wp.OpenPrinter(  # type: ignore[attr-defined]
                    name,
                    {"DesiredAccess": getattr(wp, access)},
                )
            except Exception:
                continue
        return None

    @staticmethod
    def _apply_duplex(wp: object, handle: object, duplex_mode: int) -> None:
        for level in (2, 9):
            try:
                attrs = wp.GetPrinter(handle, level)  # type: ignore[attr-defined]
                dev_mode = attrs.get("pDevMode") if attrs else None
                if dev_mode and dev_mode.Duplex != duplex_mode:
                    dev_mode.Duplex = duplex_mode
                    wp.SetPrinter(handle, level, attrs, 0)  # type: ignore[attr-defined]
                return
            except Exception:
                continue


class MockPdfPrinter(IPrinter):
    """Simulates printing for non-Windows environments."""

    def __init__(self, logger: ILogger) -> None:
        self._logger = logger

    def get_default_printer_name(self) -> str | None:
        return MOCK_PRINTER_NAME

    def print_file(
        self,
        file_path: Path,
        printer_name: str,
        duplex_mode: int,
    ) -> bool:
        self._logger.info(f"[СИМУЛЯЦИЯ] Печать: {file_path.name}")
        time.sleep(SIMULATION_DELAY_SECONDS)
        return True


def create_printer(logger: ILogger) -> IPrinter:
    """Factory: returns a real printer on Windows, mock otherwise."""
    win_printer = WindowsPdfPrinter(logger)
    if win_printer.is_available:
        return win_printer
    return MockPdfPrinter(logger)
