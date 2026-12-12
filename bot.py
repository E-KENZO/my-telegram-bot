import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9100514946:AAEes4HdwqUGjTV23dIAMf8p32sxyCD5q_A")
ANIMATED_STICKER_ID = "581415386203"
CUSTOM_EMOJI_ID = "5814153862033969947"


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
    await update.message.reply_text(
        "សួស្តី! វាយ /sticker សម្រាប់ animated sticker ឬ /emoji សម្រាប់ custom emoji។"
    )


async def send_animated_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_sticker(sticker=ANIMATED_STICKER_ID)


async def send_custom_emoji(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = f'នេះជា custom emoji: <tg-emoji emoji-id="{5814153862033969947}">🎉</tg-emoji>'
    await update.message.reply_text(text, parse_mode=ParseMode.HTML)


def main() -> None:
    threading.Thread(target=run_health_server, daemon=True).start()
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("sticker", send_animated_sticker))
    app.add_handler(CommandHandler("emoji", send_custom_emoji))
    app.run_polling()


if __name__ == "__main__":
    main()
    
from telegram import Update, MessageEntity, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

CUSTOM_EMOJI_ID = "6257891341682872837"  # ដាក់ custom_emoji_id របស់អ្នក

def build_custom_emoji_text(prefix: str, emoji_char: str = "⚡"):
    # បង្កើត offset និង length តាម UTF-16 code units សម្រាប់ Telegram entities
    offset = len(prefix.encode("utf-16-le")) // 2
    length = len(emoji_char.encode("utf-16-le")) // 2
    entity = MessageEntity(
        type=MessageEntity.CUSTOM_EMOJI,
        offset=offset,
        length=length,
        custom_emoji_id=CUSTOM_EMOJI_ID,
    )
    return f"{prefix}{emoji_char}", [entity]

async def send_sample_with_emoji(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text, entities = build_custom_emoji_text("បានជ្រើសរើសម៉ឺនុយ ")
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("⬅️ Back", callback_data="back_home")]
    ])
    await update.message.reply_text(
        text=text,
        entities=entities,
        reply_markup=keyboard,
    )
