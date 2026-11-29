import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).parent / ".env")

# --- ƏSAS AYARLAR ---
BOT_TOKEN = os.getenv("BOT_TOKEN", "TOKEN_YOXDUR")
ADMIN_ID = int(os.getenv("ADMIN_ID", "9068477963"))
CHANNEL_ID = os.getenv("CHANNEL_ID", "@XmarketAz")
CHANNEL_URL = f"https://t.me/{CHANNEL_ID.lstrip('@')}"
CHAT_ID = os.getenv("CHAT_ID", "@XmarketAzchat")
CHAT_URL = f"https://t.me/{CHAT_ID.lstrip('@')}"

DB_PATH = Path(__file__).parent / "xmarket.db"
BOT_USERNAME = "Xmarketazbot"  # Botunuzun username-i (referal linki üçün)

# --- BONUS VƏ LİMİTLƏR ---
DAILY_BONUS = 0.2
REFERRAL_BONUS = 0.5
MIN_WITHDRAW = 50.0
WITHDRAW_COMMISSION = 0.05  # 5% komissiya
