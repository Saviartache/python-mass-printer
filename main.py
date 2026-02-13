"""Entry point — composition root.

Creates concrete implementations, injects them into the processor,
and drives the interactive workflow.  No business logic lives here.
"""

from __future__ import annotations

import sys

from src.config.constants import CHUNK_SIZE, MODE_PRINT_PDF, MODE_WORD_TO_PDF
from src.config.settings import Settings
from src.infrastructure.logger import AppLogger
from src.services.converter import WordToPdfConverter
from src.services.file_scanner import PdfFileScanner, WordFileScanner
from src.services.printer import create_printer
from src.services.processor import DocumentProcessor
from src.ui import display, prompts
from src.ui.console import console
from src.ui.progress import create_progress


def main() -> None:
    settings = Settings.load()
    logger = AppLogger()

    # ── Header ────────────────────────────────────────────────────────
    display.show_header(settings)

    # ── Working directory ─────────────────────────────────────────────
    input_dir = prompts.prompt_working_directory()
    if not input_dir:
        return

    # ── Printer ───────────────────────────────────────────────────────
    printer = create_printer(logger)
    printer_name = settings.printer_name or printer.get_default_printer_name()

    if not printer_name:
        display.show_error("Не удалось определить принтер по умолчанию. Выход.")
        return

    display.show_info(
        f"Используется принтер: [bold green]{printer_name}[/bold green]",
    )

    if sys.platform != "win32":
        display.show_warning(
            f"Вы используете {sys.platform}. "
            "Реальная печать отключена (только Windows).",
        )

    # ── Mode selection ────────────────────────────────────────────────
    mode = prompts.prompt_mode()

    # ── Build pipeline components ─────────────────────────────────────
    scanner = PdfFileScanner() if mode == MODE_PRINT_PDF else WordFileScanner()
    converter = WordToPdfConverter(logger) if mode == MODE_WORD_TO_PDF else None

    processor = DocumentProcessor(
        scanner=scanner,
        printer=printer,
        logger=logger,
        converter=converter,
    )

    # ── Scan files ────────────────────────────────────────────────────
    files = processor.scan(input_dir)

    if not files:
        file_type = "PDF" if mode == MODE_PRINT_PDF else "Word"
        display.show_error(f"{file_type} файлы не найдены в папке input.")
        return

    total = len(files)
    display.show_info(
        f"\n[bold]Начало обработки: {total} файлов "
        f"(пакетами по {CHUNK_SIZE})[/bold]\n",
    )

    # ── Process with progress ─────────────────────────────────────────
    _run_with_progress(processor, files, printer_name, mode, total)

    display.show_success("Все операции успешно завершены!")


# ── Private helpers ───────────────────────────────────────────────────


def _run_with_progress(
    processor: DocumentProcessor,
    files: list,
    printer_name: str,
    mode: str,
    total: int,
) -> None:
    """Set up Rich progress tasks and wire callbacks into the processor."""
    with create_progress() as progress:
        task_convert = None
        task_print = None

        if mode == MODE_WORD_TO_PDF:
            task_convert = progress.add_task("Конвертация", total=total)
        task_print = progress.add_task("Печать", total=total)

        def on_convert(description: str, advance: int) -> None:
            if task_convert is not None:
                if description:
                    progress.update(task_convert, description=description)
                if advance > 0:
                    progress.advance(task_convert, advance=advance)

        def on_print(description: str, advance: int) -> None:
            if task_print is not None:
                if description:
                    progress.update(task_print, description=description)
                if advance > 0:
                    progress.advance(task_print, advance=advance)

        def on_error(message: str) -> None:
            progress.console.print(f"[red]{message}[/red]")

        processor.process(
            files=files,
            printer_name=printer_name,
            mode=mode,
            on_convert_progress=on_convert,
            on_print_progress=on_print,
            on_error=on_error,
        )


if __name__ == "__main__":
    main()
