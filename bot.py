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

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9100514946:AAEes4HdwqUGjTV23dIAMf8p32sxyCD5q_A")
ANIMATED_STICKER_ID = "581415386203"
CUSTOM_EMOJI_ID = "6257891341682872837"

MAIN_MENU = ReplyKeyboardMarkup(
    [
        ["ម៉ឺនុយព័ត៌មាន", "របៀបប្រើ"],
        ["ជំនួយ", "ព័ត៌មានទូទៅ"],
    ],
    resize_keyboard=True,
)


def info_inline_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("ℹ️ ព័ត៌មាន ១", callback_data="info_1")],
            [InlineKeyboardButton("ℹ️ ព័ត៌មាន ២", callback_data="info_2")],
            [InlineKeyboardButton("⬅️ Back", callback_data="back_menu")],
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


def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text, entities = build_custom_emoji_text("សួស្តី! ជ្រើសរើសម៉ឺនុយខាងក្រោម ")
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
    if msg == "ម៉ឺនុយព័ត៌មាន":
        text, entities = build_custom_emoji_text("ជ្រើសរើសព័ត៌មានដែលអ្នកចង់មើល ")
        await update.message.reply_text(
            text=text,
            entities=entities,
            reply_markup=info_inline_menu(),
        )
    elif msg == "របៀបប្រើ":
        await update.message.reply_text(
            "ចុចប៊ូតុងម៉ឺនុយខាងក្រោម ឬវាយ /sticker និង /emoji ដើម្បីមើលឧទាហរណ៍។"
        )
    elif msg == "ជំនួយ":
        await update.message.reply_text("ផ្នែកជំនួយ៖ សូមពិនិត្យមើលព័ត៌មានណែនាំក្នុងម៉ឺនុយ។")
    elif msg == "ព័ត៌មានទូទៅ":
        await update.message.reply_text("នេះជាផ្នែកបង្ហាញព័ត៌មានទូទៅរបស់ bot។")


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    if query.data == "info_1":
        await query.edit_message_text(
            "អ្នកកំពុងមើល ព័ត៌មាន ១។",
            reply_markup=info_inline_menu(),
        )
    elif query.data == "info_2":
        await query.edit_message_text(
            "អ្នកកំពុងមើល ព័ត៌មាន ២។",
            reply_markup=info_inline_menu(),
        )
    elif query.data == "back_menu":
        await query.edit_message_text("បានត្រឡប់ចេញពីបញ្ជីព័ត៌មាន។")


def main() -> None:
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
