"""Custom exception hierarchy for the application.

A single base class (`AppError`) allows callers to catch all
domain-specific errors in one place when needed.
"""


class AppError(Exception):
    """Base exception for every domain error."""


class ConversionError(AppError):
    """A document could not be converted."""


class PrintError(AppError):
    """A document could not be printed."""


class ScanError(AppError):
    """File scanning failed."""


class PlatformError(AppError):
    """A required platform feature is unavailable."""
