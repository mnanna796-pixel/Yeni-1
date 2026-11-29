from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from config import CHANNEL_URL, CHAT_URL, ADMIN_ID

# --- ƏSAS MENYU ---
def main_menu(user_id: int):
    kb = [
        [KeyboardButton(text="🛒 Xmarket"), KeyboardButton(text="👤 Profilim")],
        [KeyboardButton(text="💰 Balansım"), KeyboardButton(text="🎁 Gündəlik bonus")],
        [KeyboardButton(text="📋 Tapşırıqlar"), KeyboardButton(text="👥 Referal sistemi")],
        [KeyboardButton(text="📢 Kanal reklamı"), KeyboardButton(text="🤖 Bot reklamı")],
        [KeyboardButton(text="💬 Dəstək"), KeyboardButton(text="📜 Qaydalar")]
    ]
    if user_id == ADMIN_ID:
        kb.append([KeyboardButton(text="⚙️ Admin Paneli")])
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

# --- MƏCBURİ ABUNƏLİK ---
def sub_kb():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📢 Kanala qoşul", url=CHANNEL_URL))
    builder.row(InlineKeyboardButton(text="👥 Qrupa qoşul", url=CHAT_URL))
    builder.row(InlineKeyboardButton(text="✅ Üzvlüyü yoxla", callback_data="check_sub"))
    return builder.as_markup()

# --- MARKET KATEQORİYALARI ---
def market_kb():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📦 Ümumi Məhsullar", callback_data="cat_general"))
    builder.row(InlineKeyboardButton(text="🎮 PUBG Məhsulları", callback_data="cat_pubg"))
    builder.row(InlineKeyboardButton(text="🔑 Hesablar", callback_data="cat_accounts"))
    builder.row(InlineKeyboardButton(text="🛍 Sifarişlərim", callback_data="my_orders"))
    builder.row(InlineKeyboardButton(text="🔙 Geri", callback_data="back_main"))
    return builder.as_markup()

# --- PROFİL ALT MENYUSU ---
def profile_kb():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="👑 VIP Mağaza", callback_data="vip_shop"))
    builder.row(InlineKeyboardButton(text="💎 VIP Əldə Et", callback_data="get_vip"))
    builder.row(InlineKeyboardButton(text="🎟 Promo Kod", callback_data="promo_code"))
    builder.row(InlineKeyboardButton(text="🔄 Coin Transferi", callback_data="transfer_coin"))
    builder.row(InlineKeyboardButton(text="💸 Pul Çıxarışı", callback_data="withdraw"))
    builder.row(InlineKeyboardButton(text="📈 Liderlər Cədvəli", callback_data="leaderboard"))
    builder.row(InlineKeyboardButton(text="🧾 Əməliyyat Tarixçəsi", callback_data="history"))
    builder.row(InlineKeyboardButton(text="🔙 Geri", callback_data="back_main"))
    return builder.as_markup()

# --- ADMIN PANELİ ---
def admin_kb():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="📊 Statistika", callback_data="admin_stats"))
    builder.row(InlineKeyboardButton(text="👥 İstifadəçilər", callback_data="admin_users"))
    builder.row(InlineKeyboardButton(text="📢 Reklamlar", callback_data="admin_ads"))
    builder.row(InlineKeyboardButton(text="🛒 Xmarket İdarəetməsi", callback_data="admin_market"))
    builder.row(InlineKeyboardButton(text="📋 Tapşırıq Yarat", callback_data="admin_add_task"))
    builder.row(InlineKeyboardButton(text="🎁 Bonus Parametrləri", callback_data="admin_bonus"))
    builder.row(InlineKeyboardButton(text="🎟 Promo Kod", callback_data="admin_promo"))
    builder.row(InlineKeyboardButton(text="📩 Kütləvi Mesaj", callback_data="admin_broadcast"))
    builder.row(InlineKeyboardButton(text="💸 Pul Çıxarışları", callback_data="admin_withdraws"))
    builder.row(InlineKeyboardButton(text="🔙 Bağla", callback_data="admin_close"))
    return builder.as_markup()

# --- REKLAM TƏSDİQ DÜYMƏLƏRİ (Admin üçün) ---
def admin_ad_confirm_kb(ad_id: int):
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Təsdiqlə", callback_data=f"ad_app_{ad_id}"),
        InlineKeyboardButton(text="❌ Rədd et", callback_data=f"ad_rej_{ad_id}")
    )
    return builder.as_markup()
