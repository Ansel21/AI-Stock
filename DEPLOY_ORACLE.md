# Oracle Cloud Deployment Guide

## Step 1: Create Oracle Cloud Free Tier Account
1. Go to https://cloud.oracle.com/
2. Sign up for free tier (needs credit card for verification — never charged)
3. Choose region: **India South (Hyderabad)** for lowest latency

## Step 2: Create a Free VM
1. Go to **Compute → Instances → Create Instance**
2. Settings:
   - Name: `stock-bot`
   - Image: **Oracle Linux 8** or **Ubuntu 22.04** (Canonical)
   - Shape: **VM.Standard.A1.Flex** (ARM) — 1 OCPU, 6 GB RAM (free forever)
   - Download the SSH key pair when prompted (save the .key file!)
3. Click **Create**
4. Wait for status: **RUNNING**
5. Note the **Public IP Address**

## Step 3: Connect to Your VM
Open PowerShell/Terminal:
```bash
ssh -i ~/path/to/your-key.key ubuntu@<YOUR_PUBLIC_IP>
```
(Use `opc@` instead of `ubuntu@` if you chose Oracle Linux)

## Step 4: Install Python & Dependencies
```bash
# Ubuntu
sudo apt update && sudo apt install -y python3 python3-pip python3-venv

# Create project folder
mkdir ~/stock-bot && cd ~/stock-bot

# Create virtual environment
python3 -m venv venv
source venv/bin/activate
```

## Step 5: Upload Your Code
From your **local machine** (PowerShell):
```powershell
# Upload all project files (except .env and debug files)
scp -i ~/path/to/your-key.key config.py data_fetcher.py bot.py scheduler.py requirements.txt ubuntu@<YOUR_PUBLIC_IP>:~/stock-bot/
```

## Step 6: Set Environment Variables Securely
On the VM, create the .env file directly (never upload it via git):
```bash
cd ~/stock-bot
cat > .env << 'EOF'
BOT_TOKEN=8757735885:AAE4KIFpfZZ7ok2Ule6hfaMODKwjKvSBjJo
CHAT_ID=6807832051
MORNING_SEND_TIME=08:00
EOF

# Lock permissions — only your user can read it
chmod 600 .env
```

## Step 7: Install Python Packages
```bash
cd ~/stock-bot
source venv/bin/activate
pip install -r requirements.txt
```

## Step 8: Test the Bot
```bash
source venv/bin/activate
python bot.py
```
Send /start in Telegram — if it replies, Ctrl+C and proceed.

## Step 9: Run as a System Service (survives reboot)
```bash
sudo tee /etc/systemd/service/stock-bot.service << EOF
[Unit]
Description=Stock Market Telegram Bot
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$HOME/stock-bot
Environment="PATH=$HOME/stock-bot/venv/bin:/usr/bin"
EnvironmentFile=$HOME/stock-bot/.env
ExecStart=$HOME/stock-bot/venv/bin/python bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable stock-bot
sudo systemctl start stock-bot
```

## Step 10: Check It's Running
```bash
sudo systemctl status stock-bot
# Should show "active (running)"

# View logs
sudo journalctl -u stock-bot -f
```

## Useful Commands
```bash
# Restart bot after code changes
sudo systemctl restart stock-bot

# Stop bot
sudo systemctl stop stock-bot

# View recent logs
sudo journalctl -u stock-bot --since "10 minutes ago"
```

## Security Checklist
- [x] .env file has `chmod 600` (only owner can read)
- [x] .env is in .gitignore (never pushed to git)
- [x] No credentials in source code
- [x] Bot token not logged or printed
- [x] VM firewall: only SSH (port 22) open by default — that's fine, bot uses outbound HTTPS only
- [ ] Optional: Set up SSH key-only auth, disable password login
- [ ] Optional: Enable Oracle Cloud firewall rules (default is secure)

## If You Need to Update Code Later
```bash
# From your local machine
scp -i ~/path/to/your-key.key bot.py data_fetcher.py ubuntu@<YOUR_PUBLIC_IP>:~/stock-bot/

# Then on the VM
sudo systemctl restart stock-bot
```
