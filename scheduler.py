"""
Scheduler that auto-sends morning market data to your Telegram at a set time.
Run this script and keep it running — it will send data every weekday morning.
"""

import logging
import asyncio
from datetime import datetime, time
from telegram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from data_fetcher import fetch_all_morning_data
from config import BOT_TOKEN, CHAT_ID, MORNING_SEND_TIME

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

MAX_MSG_LEN = 4096


async def send_long_message(bot: Bot, chat_id: str, text: str):
    """Send long messages by splitting at line boundaries."""
    if len(text) <= MAX_MSG_LEN:
        await bot.send_message(chat_id=chat_id, text=text)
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
        await bot.send_message(chat_id=chat_id, text=chunk)


async def send_morning_data():
    """Fetch market data and send to Telegram."""
    logger.info("Triggered morning data send...")
    try:
        bot = Bot(token=BOT_TOKEN)
        data = fetch_all_morning_data()
        await send_long_message(bot, CHAT_ID, data)
        logger.info("Morning data sent successfully!")
    except Exception as e:
        logger.error(f"Failed to send morning data: {e}")
        try:
            bot = Bot(token=BOT_TOKEN)
            await bot.send_message(
                chat_id=CHAT_ID,
                text=f"❌ Morning data fetch failed: {e}\nUse /data in the bot to retry manually.",
            )
        except Exception:
            logger.error("Could not even send error notification.")


def main():
    if not BOT_TOKEN or not CHAT_ID:
        print("❌ ERROR: BOT_TOKEN and CHAT_ID not set!")
        print("   Set them in .env file or as environment variables.")
        print("   1. Get BOT_TOKEN from @BotFather on Telegram")
        print("   2. Run bot.py, send /start to the bot, copy your Chat ID")
        return

    hour, minute = MORNING_SEND_TIME.split(":")

    scheduler = AsyncIOScheduler(timezone="Asia/Kolkata")

    # Run Monday–Friday at the configured time
    scheduler.add_job(
        send_morning_data,
        CronTrigger(
            day_of_week="mon-fri",
            hour=int(hour),
            minute=int(minute),
            timezone="Asia/Kolkata",
        ),
        id="morning_data",
        name="Send morning market data",
    )

    scheduler.start()
    logger.info(
        f"Scheduler running. Will send data Mon-Fri at {MORNING_SEND_TIME} IST."
    )
    logger.info("Press Ctrl+C to stop.")

    # Keep the event loop running
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_forever()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped.")
        scheduler.shutdown()


if __name__ == "__main__":
    main()
