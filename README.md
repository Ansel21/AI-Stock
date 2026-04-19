# 🇮🇳 Indian Stock Market Telegram Bot

Sends you formatted NSE market data (gainers, losers, FII/DII, sectors) every morning on Telegram — ready to paste to your AI analyst.

## Setup (5 minutes)

### Step 1: Create a Telegram Bot
1. Open Telegram, search for **@BotFather**
2. Send `/newbot`
3. Give it a name (e.g., "My Stock Bot")
4. Give it a username (e.g., `my_stock_data_bot`)
5. **Copy the API token** BotFather gives you

### Step 2: Install Python Dependencies
```bash
cd "AI Stock"
pip install -r requirements.txt
```

### Step 3: Configure
Open `config.py` and paste your bot token:
```python
BOT_TOKEN = "7123456789:AAH..."   # your token from BotFather
```

### Step 4: Get Your Chat ID
```bash
python bot.py
```
- Open Telegram, find your bot, send `/start`
- The bot will reply with your **Chat ID**
- Copy it into `config.py`:
```python
CHAT_ID = "123456789"
```
- Press `Ctrl+C` to stop the bot

### Step 5: Run!

**Option A — On-demand bot (interactive):**
```bash
python bot.py
```
Then use these commands in Telegram:
| Command | What it does |
|---------|-------------|
| `/data` | Full morning data dump |
| `/gainers` | Top 10 gainers + losers |
| `/fii` | FII/DII cash flows |
| `/sectors` | Sector heatmap |
| `/help` | All commands |

**Option B — Auto-scheduled (set and forget):**
```bash
python scheduler.py
```
Sends full data automatically at 8:00 AM IST every weekday. Change the time in `config.py`.

## File Structure
```
AI Stock/
├── config.py          # Your bot token, chat ID, settings
├── data_fetcher.py    # Fetches data from NSE APIs
├── bot.py             # Interactive Telegram bot
├── scheduler.py       # Auto-send on schedule
├── requirements.txt   # Python dependencies
└── README.md          # This file
```

## Sample Output
```
🇮🇳 INDIAN MARKET DATA — 19 Apr 2026, 08:00 AM IST
==================================================
📊 MARKET SUMMARY
  NIFTY 50: 24,350.25 (+0.85%)
  Open: 24,200.00 | High: 24,400.10 | Low: 24,180.55

💰 FII/DII CASH MARKET ACTIVITY
Category  Buy (₹Cr)   Sell (₹Cr)    Net (₹Cr)
----------------------------------------------
FII         8,234        7,102        +1,132
DII         6,891        7,445          -554

📈 TOP GAINERS (NIFTY)
Ticker           LTP      % Chg       Volume
------------------------------------------------
TATAMOTORS     ₹  985.40  +4.25%      12,345,678
...

🏭 SECTOR HEATMAP
Sector               Value    % Change
------------------------------------------
NIFTY BANK          52,140     +1.23%
NIFTY IT            38,920     -0.45%
...
```

## Troubleshooting
- **"Data unavailable"** — NSE blocks too many requests. Wait a minute and retry.
- **Bot not responding** — Make sure `bot.py` is running. Check your BOT_TOKEN.
- **Scheduler not sending** — Ensure CHAT_ID is set in config.py. Check logs.

## Free Hosting (Optional)
To run 24/7 without keeping your PC on:
- **PythonAnywhere** (free tier) — run `scheduler.py`
- **Railway.app** (free tier) — deploy the whole folder
- **Oracle Cloud free tier** — always-free VM, run with `nohup python scheduler.py &`
