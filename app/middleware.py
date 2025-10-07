from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from functools import wraps

from telegram import BotCommand, ReplyKeyboardRemove, Update
from telegram.ext import ContextTypes

from app import utils

logger = logging.getLogger(__name__)
HandlerFunction = Callable[[Update, ContextTypes.DEFAULT_TYPE], Awaitable[None]]


def require_registration(handler: HandlerFunction) -> HandlerFunction:
    """Decorator to ensure the user is registered before executing the handler."""

    @wraps(handler)
    async def wrapper(
        update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> BotCommand | None:
        message = update.message
        if not message:
            return None  # ignore non-message updates

        user = update.effective_user
        if not user or context.user_data is None:
            return None

        text = message.text or ""

        # Skip check if user is starting registration or already in registration
        if (
            text.startswith("/register")
            or context.user_data.get("state", "") == "Registration"
        ):
            return await handler(update, context)

        # Check if user exists in DB
        if not utils.get_user(user.id):
            logger.info("User %d %s isn't registered", user.id, user.username or "")
            await message.reply_text(
                "You're not registered. Please press /register to continue.",
                reply_markup=ReplyKeyboardRemove(),
            )
            # Stop further handlers for this update
            context.user_data["skip_handlers"] = True
            return None

        return await handler(update, context)  # type: ignore

    return wrapper  # type: ignore[return-value]
