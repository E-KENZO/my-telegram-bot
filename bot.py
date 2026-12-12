import os
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9100514946:AAEes4HdwqUGjTV23dIAMf8p32sxyCD5q_A")
ANIMATED_STICKER_ID = "581415386203"
CUSTOM_EMOJI_ID = "5814153862033969947"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "សួស្តី! វាយ /sticker សម្រាប់ animated sticker ឬ /emoji សម្រាប់ custom emoji។"
    )


async def send_animated_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_sticker(sticker=ANIMATED_STICKER_ID)


async def send_custom_emoji(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = f'នេះជា custom emoji: <tg-emoji emoji-id="{CUSTOM_EMOJI_ID}">🎉</tg-emoji>'
    await update.message.reply_text(text, parse_mode=ParseMode.HTML)


def main() -> None:
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("sticker", send_animated_sticker))
    app.add_handler(CommandHandler("emoji", send_custom_emoji))
    app.run_polling()


if __name__ == "__main__":
    main()
