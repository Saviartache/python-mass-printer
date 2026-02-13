"""Shared Rich console instance.

Every UI module imports the same ``console`` object so that output
is coordinated through a single stream.
"""

from rich.console import Console

console = Console()
