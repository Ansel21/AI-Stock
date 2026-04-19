"""
Telegram Bot for Indian Stock Market Morning Data.
Commands:
  /start    — Register your chat ID and get welcome message
  /data     — Fetch and send full morning market data now
  /gainers  — Top gainers only
  /losers   — Top losers only
  /fii      — FII/DII data only
  /sectors  — Sector heatmap only
  /help     — Show all commands
"""

import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from data_fetcher import (
    NSESession,
    fetch_all_morning_data,
    fetch_top_gainers_losers,
    fetch_fii_dii_data,
    fetch_sector_performance,
    fetch_market_summary,
)
from config import BOT_TOKEN

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

MAX_MSG_LEN = 4096  # Telegram message length limit


async def split_and_send(update: Update, text: str):
    """Send long messages by splitting at line boundaries."""
    if len(text) <= MAX_MSG_LEN:
        await update.message.reply_text(text)
        return

    chunks = []
    current = ""
    for line in text.split("\n"):
        if len(current) + len(line) + 1 > MAX_MSG_LEN:
            chunks.append(current)
            current = line
        else:
            current = current + "\n" + line if current else line
    if current:
        chunks.append(current)

    for chunk in chunks:
        await update.message.reply_text(chunk)


# === COMMAND HANDLERS ===

async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start — show welcome and chat ID."""
    chat_id = update.effective_chat.id
    welcome = (
        f"✅ Bot is active!\n\n"
        f"Your Chat ID: {chat_id}\n"
        f"(Save this in config.py for auto-scheduled messages)\n\n"
        f"Commands:\n"
        f"/data — Full morning market data\n"
        f"/gainers — Top gainers\n"
        f"/losers — Top losers (coming via same endpoint)\n"
        f"/fii — FII/DII flows\n"
        f"/sectors — Sector heatmap\n"
        f"/help — Show all commands"
    )
    await update.message.reply_text(welcome)


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help."""
    help_text = (
        "📊 Stock Market Bot Commands:\n\n"
        "/data — Full morning data (gainers, losers, FII/DII, sectors)\n"
        "/gainers — Top 10 gainers only\n"
        "/fii — FII/DII cash market flows\n"
        "/sectors — Nifty sectoral index heatmap\n"
        "/help — This message\n\n"
        "💡 Tip: Use /data every morning, copy the message, "
        "and paste it to your AI analyst for trade picks."
    )
    await update.message.reply_text(help_text)


async def cmd_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /data — fetch and send all morning data."""
    await update.message.reply_text("⏳ Fetching market data... please wait 15-30 seconds.")
    try:
        data = fetch_all_morning_data()
        await split_and_send(update, data)
    except Exception as e:
        logger.error(f"Error fetching data: {e}")
        await update.message.reply_text(f"❌ Error fetching data: {e}\nTry again in a minute.")


async def cmd_gainers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /gainers — top gainers/losers."""
    await update.message.reply_text("⏳ Fetching top movers...")
    try:
        nse = NSESession()
        data = fetch_top_gainers_losers(nse)
        await split_and_send(update, data)
    except Exception as e:
        logger.error(f"Error: {e}")
        await update.message.reply_text(f"❌ Error: {e}")


async def cmd_fii(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /fii — FII/DII data."""
    await update.message.reply_text("⏳ Fetching FII/DII data...")
    try:
        nse = NSESession()
        data = fetch_fii_dii_data(nse)
        await split_and_send(update, data)
    except Exception as e:
        logger.error(f"Error: {e}")
        await update.message.reply_text(f"❌ Error: {e}")


async def cmd_sectors(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /sectors — sector heatmap."""
    await update.message.reply_text("⏳ Fetching sector data... (this takes ~15 sec)")
    try:
        nse = NSESession()
        data = fetch_sector_performance(nse)
        await split_and_send(update, data)
    except Exception as e:
        logger.error(f"Error: {e}")
        await update.message.reply_text(f"❌ Error: {e}")


def main():
    """Start the bot."""
    if not BOT_TOKEN:
        print("❌ ERROR: BOT_TOKEN not set!")
        print("   Set it in .env file or as environment variable.")
        return

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("help", cmd_help))
    app.add_handler(CommandHandler("data", cmd_data))
    app.add_handler(CommandHandler("gainers", cmd_gainers))
    app.add_handler(CommandHandler("fii", cmd_fii))
    app.add_handler(CommandHandler("sectors", cmd_sectors))

    # Debug: log any message that doesn't match a command
    async def debug_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
        logger.info(f"Received message from {update.effective_chat.id}: {update.message.text}")
    app.add_handler(MessageHandler(filters.ALL, debug_handler))

    logger.info("Bot started. Press Ctrl+C to stop.")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
