"""
Configuration for the Stock Market Telegram Bot.
Reads secrets from environment variables or .env file.
"""

import os
from dotenv import load_dotenv

# Load .env file if it exists (local dev)
load_dotenv()

# === TELEGRAM SETTINGS ===
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
CHAT_ID = os.environ.get("CHAT_ID", "")

# === SCHEDULE SETTINGS ===
# Time to send morning data (24h format, IST)
MORNING_SEND_TIME = os.environ.get("MORNING_SEND_TIME", "08:00")

# === DATA SETTINGS ===
# NSE headers to mimic browser requests
NSE_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/",
}

# Number of top gainers/losers to fetch
TOP_N_MOVERS = 10
