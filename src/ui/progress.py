"""Rich progress-bar factory.

Encapsulates the Rich progress configuration so that the rest of the
application never constructs progress bars directly.
"""

from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeRemainingColumn,
)

from src.ui.console import console


def create_progress() -> Progress:
    """Return a pre-configured :class:`~rich.progress.Progress` instance."""
    return Progress(
        SpinnerColumn(),
        TextColumn("[bold blue]{task.description}", justify="right"),
        BarColumn(bar_width=None),
        "[progress.percentage]{task.percentage:>3.1f}%",
        "•",
        TextColumn("[bold green]{task.completed}/{task.total}"),
        "•",
        TimeRemainingColumn(),
        console=console,
    )
