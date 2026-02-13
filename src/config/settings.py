"""Application settings loaded from environment variables.

Sensitive and environment-specific values are read from a `.env` file
via python-dotenv, keeping them out of version control.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    """Immutable application settings sourced from the environment."""

    author_name: str
    author_org: str
    printer_name: str

    @classmethod
    def load(cls) -> Settings:
        """Load settings from the `.env` file next to the project root."""
        env_path = Path(__file__).resolve().parent.parent.parent / ".env"
        load_dotenv(env_path)

        return cls(
            author_name=os.getenv("AUTHOR_NAME", ""),
            author_org=os.getenv("AUTHOR_ORG", ""),
            printer_name=os.getenv("PRINTER_NAME", ""),
        )
