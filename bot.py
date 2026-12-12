import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

from telegram import (
    Update,
    ReplyKeyboardMarkup,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    MessageEntity,
)
from telegram.constants import ParseMode
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9100514946:AAEJOaBeg9GjnRWkxTZ3eQblT_TXfmq4dxo")
ANIMATED_STICKER_ID = "581415386203"
CUSTOM_EMOJI_ID = "6257891341682872837"

MAIN_MENU = ReplyKeyboardMarkup(
    [
        ["សេវាហាង", "របៀបប្រើ"],
        ["ជំនួយ"],
    ],
    resize_keyboard=True,
)


def service_inline_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("ℹ️ សេវាព័ត៌មាន ១", callback_data="srv_1")],
            [InlineKeyboardButton("ℹ️ សេវាព័ត៌មាន ២", callback_data="srv_2")],
            [InlineKeyboardButton("⬅️ ត្រឡប់ម៉ឺនុយ", callback_data="back_main")],
        ]
    )


def build_custom_emoji_text(prefix: str, emoji_char: str = "⚡"):
    offset = len(prefix.encode("utf-16-le")) // 2
    length = len(emoji_char.encode("utf-16-le")) // 2

    entity = MessageEntity(
        type=MessageEntity.CUSTOM_EMOJI,
        offset=offset,
        length=length,
        custom_emoji_id=CUSTOM_EMOJI_ID,
    )

    return f"{prefix}{emoji_char}", [entity]


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()


def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text, entities = build_custom_emoji_text("សួស្តី! សូមជ្រើសរើសម៉ឺនុយខាងក្រោម ")
    await update.message.reply_text(
        text=text,
        entities=entities,
        reply_markup=MAIN_MENU,
    )


async def send_animated_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_sticker(sticker=ANIMATED_STICKER_ID)


async def send_custom_emoji(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = f'នេះជា custom emoji: <tg-emoji emoji-id="{CUSTOM_EMOJI_ID}">🎉</tg-emoji>'
    await update.message.reply_text(text, parse_mode=ParseMode.HTML)


async def handle_menu_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.message.text

    if msg == "សេវាហាង":
        text, entities = build_custom_emoji_text("ជ្រើសរើសព័ត៌មានសេវា ")
        await update.message.reply_text(
            text=text,
            entities=entities,
            reply_markup=service_inline_menu(),
        )
    elif msg == "របៀបប្រើ":
        await update.message.reply_text(
            "📖 របៀបប្រើប្រាស់ Bot\n"
            "ចុចប៊ូតុងម៉ឺនុយខាងក្រោម ឬវាយ /sticker និង /emoji ដើម្បីមើលឧទាហរណ៍។",
            reply_markup=MAIN_MENU,
        )
    elif msg == "ជំនួយ":
        await update.message.reply_text(
            "🛠️ ផ្នែកជំនួយ\n"
            "នេះជាផ្នែកផ្តល់ព័ត៌មានណែនាំទូទៅ។",
            reply_markup=MAIN_MENU,
        )


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    if query.data == "srv_1":
        await query.edit_message_text(
            "អ្នកកំពុងមើល សេវាព័ត៌មាន ១។",
            reply_markup=service_inline_menu(),
        )
    elif query.data == "srv_2":
        await query.edit_message_text(
            "អ្នកកំពុងមើល សេវាព័ត៌មាន ២។",
            reply_markup=service_inline_menu(),
        )
    elif query.data == "back_main":
        await query.edit_message_text("🏠 បានត្រឡប់ទៅម៉ឺនុយមេ។")


def main() -> None:
    if not BOT_TOKEN:
        raise ValueError("Please set BOT_TOKEN environment variable.")

    threading.Thread(target=run_health_server, daemon=True).start()

    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("sticker", send_animated_sticker))
    app.add_handler(CommandHandler("emoji", send_custom_emoji))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_menu_text))
    app.add_handler(CallbackQueryHandler(handle_callback))

    app.run_polling()


if __name__ == "__main__":
    main()
