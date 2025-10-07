from telegram import ReplyKeyboardRemove, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

from app import middleware, utils


@middleware.require_registration
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_chat or not update.effective_user:
        return

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=f"""Greetings, {utils.get_user_appeal(update.effective_user)}! Let's start.


🧠 To add a new word — press /add
📚 To review your dictionary — press /review
⚙️ Settings — /settings
❌ To cancel an action — /cancel
        """,
    )


async def cmd_cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_chat:
        return

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="❌ Action canceled.",
        reply_markup=ReplyKeyboardRemove(),
    )


def register_handlers_common(app: Application):
    """Register common (global) handlers."""
    app.add_handler(CommandHandler("start", cmd_start))  # type: ignore
    app.add_handler(CommandHandler("cancel", cmd_cancel))
