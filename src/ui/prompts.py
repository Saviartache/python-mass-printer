"""Interactive prompts — directory selection, mode choice, etc.

Handles graceful degradation when ``stdin`` is unavailable
(e.g. non-interactive / piped execution).
"""

from __future__ import annotations

import sys
from pathlib import Path

from rich.prompt import Confirm, Prompt

from src.config.constants import DEFAULT_MODE, INPUT_DIR_NAME, MODE_PRINT_PDF, MODE_WORD_TO_PDF
from src.ui.console import console


def prompt_working_directory() -> Path | None:
    """Ask the user for the working directory and ensure ``input/`` exists."""
    default_dir = Path.cwd()

    try:
        if not sys.stdin:
            raise RuntimeError("No stdin")

        path_str = Prompt.ask(
            "Введите рабочую директорию (содержащую папку 'input')",
            default=str(default_dir),
        )
    except (RuntimeError, EOFError, OSError, AttributeError):
        console.print(
            "[yellow]Запуск в неинтерактивном режиме. "
            "Используется текущая директория.[/yellow]",
        )
        path_str = str(default_dir)

    input_path = Path(path_str) / INPUT_DIR_NAME

    if not input_path.exists():
        if not _confirm_create_directory(input_path):
            console.print("[red]Требуется папка входных данных.[/red]")
            return None

        input_path.mkdir(parents=True, exist_ok=True)
        console.print(f"[green]Папка '{INPUT_DIR_NAME}' создана.[/green]")

    return input_path


def prompt_mode() -> str:
    """Let the user choose between PDF-only and Word-to-PDF modes."""
    console.print("\n[bold]Выберите режим работы:[/bold]")
    console.print(f"{MODE_PRINT_PDF}. [cyan]Печать существующих PDF[/cyan]")
    console.print(
        f"{MODE_WORD_TO_PDF}. [cyan]Печать Word -> PDF -> Печать[/cyan]",
    )

    return Prompt.ask(
        "Введите номер режима",
        choices=[MODE_PRINT_PDF, MODE_WORD_TO_PDF],
        default=DEFAULT_MODE,
    )


# ── Private helpers ───────────────────────────────────────────────────


def _confirm_create_directory(path: Path) -> bool:
    try:
        if not sys.stdin:
            raise RuntimeError("No stdin")
        return Confirm.ask(
            f"Папка {path} не существует. Создать структуру?",
        )
    except (RuntimeError, EOFError, OSError, AttributeError):
        console.print(
            f"[yellow]Создание папки '{INPUT_DIR_NAME}' по пути {path}[/yellow]",
        )
        return True
