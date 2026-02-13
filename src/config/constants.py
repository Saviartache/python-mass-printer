"""Centralized constants for the entire application.

All magic numbers, string literals, and configuration defaults
are collected here for single-point management.
"""

# ── Application metadata ─────────────────────────────────────────────
APP_TITLE: str = "Система Автоматической Печати"
APP_SUBTITLE: str = "Версия для массовой печати"
APP_VERSION: str = "v3.0 Release"

# ── File extensions ───────────────────────────────────────────────────
WORD_EXTENSIONS: tuple[str, ...] = ("*.docx", "*.doc", "*.DOCX", "*.DOC")
PDF_EXTENSIONS: tuple[str, ...] = ("*.pdf",)

# ── Directory / path names ────────────────────────────────────────────
INPUT_DIR_NAME: str = "input"
LOG_DIR_NAME: str = "logs"
LOG_FILE_NAME: str = "history.log"

# ── Logging ───────────────────────────────────────────────────────────
LOGGER_NAME: str = "tax_print_logger"
LOG_FORMAT: str = "%(asctime)s - %(message)s"
LOG_DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"

# ── Batch processing ─────────────────────────────────────────────────
CHUNK_SIZE: int = 10

# ── Printing ──────────────────────────────────────────────────────────
DEFAULT_DUPLEX_MODE: int = 2
EXAM_DUPLEX_MODE: int = 3
EXAM_KEYWORD: str = "Экзаменационный"
PRINT_DELAY_SECONDS: float = 3.0
SIMULATION_DELAY_SECONDS: float = 0.2
MOCK_PRINTER_NAME: str = "Mock Default Printer"

# ── Word COM automation ──────────────────────────────────────────────
WORD_PDF_EXPORT_FORMAT: int = 17

# ── Operation modes ──────────────────────────────────────────────────
MODE_PRINT_PDF: str = "1"
MODE_WORD_TO_PDF: str = "2"
DEFAULT_MODE: str = MODE_WORD_TO_PDF
