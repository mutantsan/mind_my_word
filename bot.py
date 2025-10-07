import logging

from telegram import BotCommand
from telegram.ext import (
    Application,
    ApplicationBuilder,
)

from app import model, utils
from app.handlers import get_handlers

logger = logging.getLogger(__name__)
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)


async def set_commands(application: Application):
    """Define visible bot commands in Telegram UI."""
    await application.bot.set_my_commands(
        [
            BotCommand(command="start", description="Почнімо."),
            BotCommand(command="add", description="Add a word."),
            BotCommand(command="review", description="Review your dictionary."),
            BotCommand(command="settings", description="Settings."),
            BotCommand(command="cancel", description="Cancel action."),
        ]
    )


if __name__ == "__main__":
    logging.info("Starting WordMinder bot...")

    model.init_db()

    application = ApplicationBuilder().token(utils.get_bot_token()).build()

    # Register handlers
    for handler in get_handlers():
        handler(application)

    application.run_polling()
