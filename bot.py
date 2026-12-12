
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

# BOT TOKEN: Set through environment variables
BOT_TOKEN = os.environ.get("9100514946:AAEJOaBeg9GjnRWkxTZ3eQblT_TXfmq4dxo")

ANIMATED_STICKER_ID = "581415386203"
CUSTOM_EMOJI_ID = "6257891341682872837"


# MAIN MENU
MAIN_MENU = ReplyKeyboardMarkup(
    [
        ["របៀបប្រើ", "ដាក់ប្រាក់"],
        ["🛒 ហាងទំនិញ"],
        ["ជំនួយ", "ប្រវត្តិទិញ"],
    ],
    resize_keyboard=True,
)


# SHOP BACK BUTTON
def shop_menu():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton(
                "⬅️ ត្រឡប់ម៉ឺនុយ",
                callback_data="back_main"
            )
        ]
    ])


# INFORMATION MENU
def info_inline_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("ℹ️ ព័ត៌មាន ១", callback_data="info_1")],
        [InlineKeyboardButton("ℹ️ ព័ត៌មាន ២", callback_data="info_2")],
        [InlineKeyboardButton("⬅️ Back", callback_data="back_menu")],
    ])


# CUSTOM EMOJI
def build_custom_emoji_text(prefix, emoji_char="⚡"):
    offset = len(prefix.encode("utf-16-le")) // 2
    length = len(emoji_char.encode("utf-16-le")) // 2

    entity = MessageEntity(
        type=MessageEntity.CUSTOM_EMOJI,
        offset=offset,
        length=length,
        custom_emoji_id=CUSTOM_EMOJI_ID,
    )

    return f"{prefix}{emoji_char}", [entity]


# HEALTH SERVER
class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")


def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


# START
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text, entities = build_custom_emoji_text(
        "សួស្តី! សូមស្វាគមន៍មកកាន់ហាង Robux Send "
    )

    await update.message.reply_text(
        text=text,
        entities=entities,
        reply_markup=MAIN_MENU,
    )


# ROBUX SHOP
async def show_shop(update: Update, context: ContextTypes.DEFAULT_TYPE):

    shop_text = (
        "🛒 ROBUX SEND SHOP 🔥\n"
        "━━━━━━━━━━━━━━━━━━\n\n"

        "🔥 Robux Send IN STOCK\n"
        "➡️ Robux Send 💵\n"
        "⏱️ ពេលវេលារំពឹងទុក 1-2 minutes ✔️\n\n"

        "💎 ROBUX PACKAGES\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "50 Robux     = $0.40 ✔️\n"
        "100 Robux   = $0.80 ✔️\n"
        "200 Robux   = $1.70 ✔️\n"
        "300 Robux   = $2.60 ✔️\n"
        "400 Robux   = $3.50 ✔️\n"
        "500 Robux   = $4.40 ✔️\n"
        "1000 Robux = $7.50 ✔️\n"
        "━━━━━━━━━━━━━━━━━━\n\n"

        "✅ សូមពិនិត្យកញ្ចប់ Robux និងតម្លៃមុនពេលបញ្ជាទិញ។\n"
        "📌 ការដឹកជញ្ជូនអាចប្រែប្រួលតាមស្ថានភាពប្រព័ន្ធ។"
    )

    await update.message.reply_text(
        shop_text,
        reply_markup=shop_menu(),
    )


# STICKER
async def send_animated_sticker(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_sticker(
        sticker=ANIMATED_STICKER_ID
    )


# CUSTOM EMOJI
async def send_custom_emoji(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    text = (
        f'នេះជា custom emoji: '
        f'<tg-emoji emoji-id="{CUSTOM_EMOJI_ID}">🎉</tg-emoji>'
    )

    await update.message.reply_text(
        text,
        parse_mode=ParseMode.HTML
    )


# MENU TEXT HANDLER
async def handle_menu_text(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    msg = update.message.text

    if msg == "🛒 ហាងទំនិញ":
        await show_shop(update, context)

    elif msg == "របៀបប្រើ":
        await update.message.reply_text(
            "📖 របៀបប្រើប្រាស់ Bot\n\n"
            "1️⃣ ជ្រើសរើសហាងទំនិញ\n"
            "2️⃣ ពិនិត្យមើលកញ្ចប់ Robux\n"
            "3️⃣ សូមរង់ចាំការណែនាំបញ្ជាទិញ។",
            reply_markup=MAIN_MENU,
        )

    elif msg == "ដាក់ប្រាក់":
        await update.message.reply_text(
            "💰 ផ្នែកដាក់ប្រាក់\n"
            "សូមទាក់ទងជំនួយដើម្បីទទួលបានព័ត៌មាន។",
            reply_markup=MAIN_MENU,
        )

    elif msg == "ជំនួយ":
        await update.message.reply_text(
            "🛠️ ផ្នែកជំនួយ\n"
            "សូមទាក់ទងអ្នកគ្រប់គ្រងហាង ប្រសិនបើអ្នកត្រូវការជំនួយ។",
            reply_markup=MAIN_MENU,
        )

    elif msg == "ប្រវត្តិទិញ":
        await update.message.reply_text(
            "📋 ប្រវត្តិទិញ\n"
            "មិនទាន់មានប្រវត្តិបញ្ជាទិញទេ។",
            reply_markup=MAIN_MENU,
        )

    elif msg == "ម៉ឺនុយព័ត៌មាន":
        text, entities = build_custom_emoji_text(
            "ជ្រើសរើសព័ត៌មានដែលអ្នកចង់មើល "
        )

        await update.message.reply_text(
            text=text,
            entities=entities,
            reply_markup=info_inline_menu(),
        )


# CALLBACK HANDLER
async def handle_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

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
        await query.edit_message_text(
            "បានត្រឡប់ចេញពីបញ្ជីព័ត៌មាន។"
        )

    elif query.data == "back_main":
        await query.edit_message_text(
            "🏠 បានត្រឡប់ទៅម៉ឺនុយមេ។"
        )


# MAIN
def main():

    if not BOT_TOKEN:
        raise ValueError("Please set BOT_TOKEN environment variable.")

    threading.Thread(
        target=run_health_server,
        daemon=True
    ).start()

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("sticker", send_animated_sticker))
    app.add_handler(CommandHandler("emoji", send_custom_emoji))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_menu_text
        )
    )

    app.add_handler(CallbackQueryHandler(handle_callback))

    app.run_polling()


if __name__ == "__main__":
    main()
