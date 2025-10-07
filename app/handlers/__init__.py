from __future__ import annotations

from collections.abc import Callable

from telegram.ext import Application

from app.handlers.common import register_handlers_common
from app.handlers.register import register_handlers


def get_handlers() -> list[Callable[[Application], None]]:
    """Return a list of functions that register handler sets."""
    return [register_handlers_common, register_handlers]
