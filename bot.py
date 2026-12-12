import os
import uuid
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer

from telegram import (
    Update, ReplyKeyboardMarkup, InlineKeyboardButton,
    InlineKeyboardMarkup, MessageEntity,
)
from telegram.constants import ParseMode
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters,
)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
ADMIN_ID_RAW = os.environ.get("ADMIN_ID", "").strip()
ADMIN_ID = int(ADMIN_ID_RAW) if ADMIN_ID_RAW.isdigit() else None
QR_FILE = os.path.join(os.path.dirname(__file__), "payment_qr.jpg")
ANIMATED_STICKER_ID = "581415386203"
CUSTOM_EMOJI_ID = "6257891341682872837"

# In-memory request history: pending requests are lost if the Render service restarts.
DEPOSITS = {}
USER_HISTORY = {}

MAIN_MENU = ReplyKeyboardMarkup(
    [
        ["🛍️ សេវាហាង", "💰 ដាក់ប្រាក់"],
        ["📜 ប្រវត្តិទិញ", "🆘 ជំនួយ"],
        ["📖 របៀបប្រើ"],
    ], resize_keyboard=True,
)

ROBUX_PACKAGES = [
    ("50 Robux", "$0.40"),
    ("100 Robux", "$0.80"),
    ("200 Robux", "$1.70"),
    ("300 Robux", "$2.60"),
    ("400 Robux", "$3.50"),
    ("500 Robux", "$4.40"),
    ("1000 Robux", "$7.50"),
]


def robux_package_keyboard():
    # Telegram clients control button styling; the green square marks each row.
    rows = [
        [InlineKeyboardButton(f"🟩 {name} — {price}", callback_data=f"pkg:{i}")]
        for i, (name, price) in enumerate(ROBUX_PACKAGES)
    ]
    rows.append([InlineKeyboardButton("⬅️ ត្រឡប់", callback_data="back_services")])
    return InlineKeyboardMarkup(rows)



def service_inline_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔥 Robux Send", callback_data="robux")],
        [InlineKeyboardButton("ℹ️ សេវាព័ត៌មាន ១", callback_data="srv_1")],
        [InlineKeyboardButton("ℹ️ សេវាព័ត៌មាន ២", callback_data="srv_2")],
        [InlineKeyboardButton("⬅️ ត្រឡប់ម៉ឺនុយ", callback_data="back_main")],
    ])


def build_custom_emoji_text(prefix: str, emoji_char: str = "⚡"):
    offset = len(prefix.encode("utf-16-le")) // 2
    length = len(emoji_char.encode("utf-16-le")) // 2
    entity = MessageEntity(type=MessageEntity.CUSTOM_EMOJI, offset=offset,
                           length=length, custom_emoji_id=CUSTOM_EMOJI_ID)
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


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text, entities = build_custom_emoji_text("សួស្តី! សូមជ្រើសរើសម៉ឺនុយខាងក្រោម ")
    await update.message.reply_text(text=text, entities=entities, reply_markup=MAIN_MENU)


async def send_animated_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_sticker(sticker=ANIMATED_STICKER_ID)


async def send_custom_emoji(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = f'នេះជា custom emoji: <tg-emoji emoji-id="{CUSTOM_EMOJI_ID}">🎉</tg-emoji>'
    await update.message.reply_text(text, parse_mode=ParseMode.HTML)


async def handle_menu_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (update.message.text or "").strip()

    if context.user_data.get("awaiting_deposit_amount"):
        try:
            amount = round(float(msg.replace(",", ".").replace("$", "")), 2)
            if amount <= 0 or amount > 10000:
                raise ValueError
        except ValueError:
            await update.message.reply_text("សូមបញ្ចូលចំនួន USD ត្រឹមត្រូវ ឧ. 5 ឬ 10.50")
            return
        context.user_data.pop("awaiting_deposit_amount", None)
        context.user_data["deposit_amount"] = amount
        context.user_data["awaiting_receipt"] = True
        await update.message.reply_photo(
            photo=open(QR_FILE, "rb"),
            caption=(f"💳 សូមស្កេន QR ដើម្បីបង់ប្រាក់ ${amount:.2f} USD។\n"
                     "បន្ទាប់ពីបង់រួច សូមផ្ញើរូប Screenshot បង្កាន់ដៃនៅទីនេះ។\n"
                     "⚠️ ការត្រួតពិនិត្យធ្វើដោយ Admin ដោយដៃ មិនមែនស្វ័យប្រវត្តិទេ។")
        )
        return

    if context.user_data.get("awaiting_receipt"):
        if update.message.photo:
            amount = context.user_data.pop("deposit_amount")
            context.user_data.pop("awaiting_receipt", None)
            request_id = uuid.uuid4().hex[:8].upper()
            user = update.effective_user
            DEPOSITS[request_id] = {
                "user_id": user.id, "amount": amount, "status": "pending",
                "created": datetime.now(timezone.utc).isoformat(),
            }
            USER_HISTORY.setdefault(user.id, []).append(request_id)
            await update.message.reply_text(
                f"✅ បានទទួលបង្កាន់ដៃហើយ។ លេខសំណើ: {request_id}\n"
                "សូមរង់ចាំ Admin ពិនិត្យ និងអនុម័ត។", reply_markup=MAIN_MENU)
            if ADMIN_ID:
                keyboard = InlineKeyboardMarkup([[
                    InlineKeyboardButton("✅ Approve", callback_data=f"dep_ok:{request_id}"),
                    InlineKeyboardButton("❌ Reject", callback_data=f"dep_no:{request_id}"),
                ]])
                caption = (f"💰 Deposit request {request_id}\nAmount: ${amount:.2f} USD\n"
                           f"User: {user.full_name}\nUser ID: {user.id}")
                await context.bot.send_photo(
                    chat_id=ADMIN_ID, photo=update.message.photo[-1].file_id,
                    caption=caption, reply_markup=keyboard)
            else:
                await update.message.reply_text(
                    "⚠️ សំណើត្រូវបានរក្សាទុកក្នុង Bot ប៉ុន្តែ Admin មិនទាន់កំណត់ ADMIN_ID នៅ Render ទេ។")
            return
        await update.message.reply_text("សូមផ្ញើរូប Screenshot បង្កាន់ដៃជារូបភាព (Photo)។")
        return

    if msg in ("🛍️ សេវាហាង", "សេវាហាង"):
        text, entities = build_custom_emoji_text("ជ្រើសរើសសេវាដែលអ្នកចង់មើល ")
        await update.message.reply_text(text=text, entities=entities,
                                        reply_markup=service_inline_menu())
    elif msg in ("💰 ដាក់ប្រាក់", "ដាក់ប្រាក់"):
        context.user_data["awaiting_deposit_amount"] = True
        await update.message.reply_text("💵 សូមបញ្ចូលចំនួនប្រាក់ដែលចង់ដាក់ជា USD (ឧ. 5 ឬ 10.50)។")
    elif msg in ("📜 ប្រវត្តិទិញ", "ប្រវត្តិទិញ"):
        ids = USER_HISTORY.get(update.effective_user.id, [])
        if not ids:
            await update.message.reply_text("មិនទាន់មានប្រវត្តិដាក់ប្រាក់ទេ។", reply_markup=MAIN_MENU)
        else:
            lines = []
            for rid in ids[-10:]:
                item = DEPOSITS.get(rid, {})
                lines.append(f"{rid} — ${item.get('amount', 0):.2f} — {item.get('status', 'unknown')}")
            await update.message.reply_text("📜 ប្រវត្តិដាក់ប្រាក់៖\n" + "\n".join(lines), reply_markup=MAIN_MENU)
    elif msg in ("🆘 ជំនួយ", "ជំនួយ"):
        await update.message.reply_text("🛠️ ផ្នែកជំនួយ\nសូមទាក់ទង Admin ប្រសិនបើមានបញ្ហា។", reply_markup=MAIN_MENU)
    elif msg in ("📖 របៀបប្រើ", "របៀបប្រើ"):
        await update.message.reply_text(
            "📖 របៀបប្រើប្រាស់ Bot\nជ្រើសរើស សេវាហាង ដើម្បីមើល Robux។\n"
            "ជ្រើសរើស ដាក់ប្រាក់ បញ្ចូល USD ស្កេន QR ហើយផ្ញើ Screenshot បង្កាន់ដៃ។",
            reply_markup=MAIN_MENU)


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data or ""

    if data == "robux":
        await query.edit_message_text(
            "🔥 Robux Send — Instock\n"
            "➡️ Robux Send 💵\n"
            "🚚 Delivery: 1–2 minutes\n\n"
            "សូមជ្រើសរើសកញ្ចប់ Robux៖",
            reply_markup=robux_package_keyboard(),
        )
    elif data.startswith("pkg:"):
        try:
            index = int(data.split(":", 1)[1])
            name, price = ROBUX_PACKAGES[index]
        except (ValueError, IndexError):
            await query.answer("កញ្ចប់មិនត្រឹមត្រូវទេ", show_alert=True)
            return
        await query.answer(f"បានជ្រើសរើស {name} — {price}", show_alert=True)
    elif data == "back_services":
        await query.edit_message_text("ជ្រើសរើសសេវាខាងក្រោម៖", reply_markup=service_inline_menu())
    elif data == "srv_1":
        await query.edit_message_text("អ្នកកំពុងមើល សេវាព័ត៌មាន ១។", reply_markup=service_inline_menu())
    elif data == "srv_2":
        await query.edit_message_text("អ្នកកំពុងមើល សេវាព័ត៌មាន ២។", reply_markup=service_inline_menu())
    elif data == "back_main":
        await query.edit_message_text("🏠 សូមប្រើម៉ឺនុយមេនៅខាងក្រោម។")
    elif data.startswith("dep_ok:") or data.startswith("dep_no:"):
        if not ADMIN_ID or query.from_user.id != ADMIN_ID:
            await query.answer("មិនមានសិទ្ធិទេ", show_alert=True)
            return
        action, request_id = data.split(":", 1)
        item = DEPOSITS.get(request_id)
        if not item or item["status"] != "pending":
            await query.edit_message_caption(caption="សំណើនេះត្រូវបានដំណើរការរួច ឬរកមិនឃើញ។")
            return
        item["status"] = "approved" if action == "dep_ok" else "rejected"
        item["reviewed_by"] = query.from_user.id
        status_text = "អនុម័ត" if action == "dep_ok" else "បដិសេធ"
        await context.bot.send_message(
            chat_id=item["user_id"],
            text=(f"{'✅' if action == 'dep_ok' else '❌'} សំណើដាក់ប្រាក់ {request_id} ត្រូវបាន {status_text}។\n"
                  f"ចំនួន: ${item['amount']:.2f} USD"))
        await query.edit_message_caption(caption=f"សំណើ {request_id} — {status_text}។")


def main():
    if not BOT_TOKEN:
        raise ValueError("Please set BOT_TOKEN environment variable.")
    if not os.path.isfile(QR_FILE):
        raise FileNotFoundError(f"QR image not found: {QR_FILE}")

    # Keep the existing Render health server and Telegram polling startup.
    threading.Thread(target=run_health_server, daemon=True).start()
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("sticker", send_animated_sticker))
    app.add_handler(CommandHandler("emoji", send_custom_emoji))
    app.add_handler(MessageHandler(filters.PHOTO, handle_menu_text))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_menu_text))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.run_polling()


if __name__ == "__main__":
    main()
