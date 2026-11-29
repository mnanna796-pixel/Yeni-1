import os
from dotenv import load_dotenv
from pathlib import Path

# .env faylını yükləyirik (əgər varsa)
load_dotenv(Path(__file__).parent / ".env")

# --- ƏSAS AYARLAR ---
BOT_TOKEN = os.getenv("BOT_TOKEN", "TOKEN_YOXDUR")
ADMIN_ID = int(os.getenv("ADMIN_ID", "9068477963"))

# Kanal Ayarları
CHANNEL_ID = os.getenv("CHANNEL_ID", "@XmarketAz")
# Əgər ID rəqəmlə başlayırsa (@ yoxdursa) link yaratmırıq, əks halda @ işarəsini silirik
if CHANNEL_ID.startswith("-100") or CHANNEL_ID.isdigit():
    CHANNEL_URL = "" # Rəqəmli ID-dən link yaratmaq olmaz
else:
    CHANNEL_URL = f"https://t.me/{CHANNEL_ID.lstrip('@')}"

# Qrup Ayarları
CHAT_ID = os.getenv("CHAT_ID", "@XmarketAzchat")
if CHAT_ID.startswith("-100") or CHAT_ID.isdigit():
    CHAT_URL = ""
else:
    CHAT_URL = f"https://t.me/{CHAT_ID.lstrip('@')}"

# Verilənlər bazası yolu
DB_PATH = Path(__file__).parent / "xmarket.db"

# Botun username-i (referal linkləri üçün)
BOT_USERNAME = "Xmarketazbot"

# --- BONUS VƏ LİMİTLƏR ---
DAILY_BONUS = 0.2
REFERRAL_BONUS = 0.5
MIN_WITHDRAW = 50.0
WITHDRAW_COMMISSION = 0.05  # 5% komissiya
