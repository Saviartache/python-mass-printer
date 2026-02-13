"""File-based logging infrastructure.

Implements :class:`~core.interfaces.ILogger` with a standard
:mod:`logging` file handler, reading all configuration from
:mod:`config.constants`.
"""

from __future__ import annotations

import logging
from pathlib import Path

from src.config.constants import (
    LOG_DATE_FORMAT,
    LOG_DIR_NAME,
    LOG_FILE_NAME,
    LOG_FORMAT,
    LOGGER_NAME,
)
from src.core.interfaces import ILogger


class AppLogger(ILogger):
    """Writes log entries to a file under the ``logs/`` directory."""

    def __init__(self) -> None:
        self._logger = self._setup()

    # ── ILogger implementation ────────────────────────────────────────

    def info(self, message: str) -> None:
        self._logger.info(message)

    def error(self, message: str) -> None:
        self._logger.error(message)

    def warning(self, message: str) -> None:
        self._logger.warning(message)

    # ── Private helpers ───────────────────────────────────────────────

    @staticmethod
    def _setup() -> logging.Logger:
        log_dir = Path.cwd() / LOG_DIR_NAME
        log_dir.mkdir(exist_ok=True)

        log_file = log_dir / LOG_FILE_NAME

        logger = logging.getLogger(LOGGER_NAME)
        logger.setLevel(logging.INFO)

        if not logger.handlers:
            handler = logging.FileHandler(log_file, encoding="utf-8")
            handler.setLevel(logging.INFO)
            handler.setFormatter(
                logging.Formatter(LOG_FORMAT, datefmt=LOG_DATE_FORMAT),
            )
            logger.addHandler(handler)

        return logger
