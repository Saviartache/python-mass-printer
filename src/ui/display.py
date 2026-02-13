"""Display components — headers, banners, styled messages.

All visual output that is *not* interactive input lives here.
"""

from __future__ import annotations

from rich.align import Align
from rich.panel import Panel

from src.config.constants import APP_SUBTITLE, APP_TITLE, APP_VERSION
from src.config.settings import Settings
from src.ui.console import console


def show_header(settings: Settings) -> None:
    """Render the application header panel."""
    console.clear()

    title = f"[bold blue]{APP_TITLE}[/bold blue]\n[dim]{APP_SUBTITLE}[/dim]"
    author = f"\nАвтор: {settings.author_name} {settings.author_org}."

    console.print(
        Panel(Align.center(title + author), subtitle=APP_VERSION),
    )


def show_success(message: str) -> None:
    console.print(Panel(f"[bold green]{message}[/bold green]"))


def show_error(message: str) -> None:
    console.print(f"[red]{message}[/red]")


def show_warning(message: str) -> None:
    console.print(f"[yellow]{message}[/yellow]")


def show_info(message: str) -> None:
    console.print(message)
