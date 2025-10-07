from __future__ import annotations

import logging

from telegram import KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from app import model, utils

logger = logging.getLogger(__name__)

ASK_CITY_NAME = 0
CONFIRMATION = 1
YES = "Yes"
NO = "No"


async def register_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if not user or context.user_data is None:
        return ConversationHandler.END

    user_id = user.id

    if model.User.get(user_id):
        await context.bot.send_message(
            chat_id=user_id, text="You're already registered!"
        )
        return ConversationHandler.END

    context.user_data["user_id"] = user_id
    context.user_data["username"] = user.username
    context.user_data["full_name"] = (
        f"{user.first_name or ''} {user.last_name or ''}".strip()
    )
    context.user_data["state"] = "Registration"

    await context.bot.send_message(
        chat_id=user_id,
        text="Let's get you registered! First, I need to know your time zone. We will do this by city name.",
    )

    await context.bot.send_message(
        chat_id=user_id,
        text="Please enter your city name (e.g., London, New York, Tokyo):",
    )

    return ASK_CITY_NAME


async def city_name_provided(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.effective_user or not update.message or context.user_data is None:
        return ConversationHandler.END

    tz_input = (update.message.text or "").strip()
    if not tz_input:
        await context.bot.send_message(
            chat_id=update.effective_user.id,
            text="Timezone cannot be empty. Please provide a valid city name.",
        )
        return ASK_CITY_NAME

    tz = utils.get_timezone_by_city(tz_input)
    context.user_data["timezone"] = tz
    context.user_data["city"] = tz_input

    # Send confirmation message
    confirm_text = (
        f"Please confirm your data:\n"
        f"Username: {context.user_data['username']}\n"
        f"Full name: {context.user_data['full_name']}\n"
        f"City: {tz_input}\n"
        f"Timezone: {tz}\n\n"
        "Is this correct?"
    )

    await context.bot.send_message(
        chat_id=update.effective_user.id,
        text=confirm_text,
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(YES), KeyboardButton(NO)]],
            resize_keyboard=True,
            one_time_keyboard=True,
        ),
    )

    return CONFIRMATION


async def confirmation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or context.user_data is None:
        return ConversationHandler.END

    text = (update.message.text or "").strip().lower()

    if text == NO:
        await update.message.reply_text(
            "Let's start over. Please enter your city name:",
            reply_markup=ReplyKeyboardRemove(),
        )
        return ASK_CITY_NAME

    # Create user in DB
    user = model.User.get_or_create(
        user_id=context.user_data["user_id"],
        username=context.user_data["username"],
        full_name=context.user_data["full_name"],
    )
    user.timezone = context.user_data["timezone"]
    model.Session.commit()

    await update.message.reply_text(
        f"User {user.full_name or user.username} successfully registered!",
        reply_markup=ReplyKeyboardRemove(),
    )
    context.user_data.clear()
    return ConversationHandler.END


def register_handlers(app: Application):
    """Register the minimal registration conversation with confirmation."""
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("register", register_start)],
        states={
            ASK_CITY_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, city_name_provided)
            ],
            CONFIRMATION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, confirmation)
            ],
        },
        fallbacks=[],
    )
    app.add_handler(conv_handler)
