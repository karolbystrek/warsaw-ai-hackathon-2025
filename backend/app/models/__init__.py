"""Models package for backend.app.models

This file exposes commonly-used model classes for convenience.
"""

from .mail import EmailMessage
from .thread import EmailThread

__all__ = [
    "EmailMessage",
    "EmailThread",
]

