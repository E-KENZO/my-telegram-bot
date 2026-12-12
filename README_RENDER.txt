Render environment variables required:
BOT_TOKEN = your NEW Telegram bot token (set privately in Render; do not put it in source code)
ADMIN_ID = your Telegram numeric user ID (so the bot can send deposit receipts for manual review)

Keep the existing Render Web Service health-check configuration. The bot listens on PORT (default 10000) and uses Telegram polling.
The QR flow is manual: customer enters USD amount, scans payment_qr.jpg, sends a receipt photo, and ADMIN_ID approves/rejects it in Telegram.
Note: deposit requests/history are currently in memory and are cleared if the Render service restarts. No automatic bank verification or wallet balance is implemented.
