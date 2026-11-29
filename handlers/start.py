from aiogram import types, F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.enums import ChatMemberStatus
import aiosqlite

from config import DB_PATH, ADMIN_ID, CHANNEL_ID, CHAT_ID
from keyboards import main_menu, sub_kb
from datetime import datetime

router = Router()

# --- MƏCBURİ ABUNƏLİK YOXLAMASI ---
async def check_sub(user_id: int) -> bool:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT chat_id FROM force_subs") as cursor:
            channels = await cursor.fetchall()
    
    for (chat_id,) in channels:
        try:
            member = await router.bot.get_chat_member(chat_id=chat_id, user_id=user_id)
            if member.status in [ChatMemberStatus.LEFT, ChatMemberStatus.KICKED]:
                return False
        except Exception:
            return False # Əgər bot admin deyilsə və ya xəta varsa, keçməsin
    return True

# --- /START KOMANDASI ---
@router.message(CommandStart())
async def start_cmd(message: types.Message, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    
    # Referal ID-ni yoxla
    args = message.text.split()
    ref_id = None
    if len(args) > 1 and args[1].startswith("ref_"):
        try:
            ref_id = int(args[1].split("_")[1])
            if ref_id == user_id: ref_id = None # Özünü dəvət edə bilməz
        except ValueError:
            pass

    # İstifadəçini bazaya yaz
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,)) as cursor:
            user_exists = await cursor.fetchone()
            
            if not user_exists:
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                await db.execute(
                    "INSERT INTO users (user_id, full_name, username, referal_id, reg_date) VALUES (?, ?, ?, ?, ?)",
                    (user_id, message.from_user.full_name, message.from_user.username, ref_id, now)
                )
                # Referala bonus ver
                if ref_id:
                    await db.execute("UPDATE users SET balance = balance + 0.5, referal_count = referal_count + 1 WHERE user_id = ?", (ref_id,))
                    try:
                        await message.bot.send_message(ref_id, "🎉 Sizin linkinizlə yeni istifadəçi qoşuldu! +0.5 Coin qazandınız.")
                    except:
                        pass
                await db.commit()

    # Abunəliyi yoxla
    if not await check_sub(user_id):
        await message.answer(
            "Salam! 👋\nBotdan istifadə etmək üçün aşağıdakı kanal və qruplara qoşulmalısınız.\n"
            "Qoşulduqdan sonra **'✅ Üzvlüyü yoxla'** düyməsinə basın.",
            reply_markup=sub_kb()
        )
    else:
        await message.answer(
            f"Salam, **{message.from_user.first_name}**! 👋\nRəsmi Xmarket botuna xoş gəldiniz.",
            reply_markup=main_menu(user_id),
            parse_mode="Markdown"
        )

# --- YOXLA DÜYMƏSİ ---
@router.callback_query(F.data == "check_sub")
async def cb_check_sub(callback: types.CallbackQuery):
    if await check_sub(callback.from_user.id):
        await callback.message.delete()
        await callback.message.answer(
            "✅ Təşəkkür edirik! İndi botdan tam istifadə edə bilərsiniz.",
            reply_markup=main_menu(callback.from_user.id)
        )
    else:
        await callback.answer("❌ Zəhmət olmasa bütün kanal və qruplara qoşulun!", show_alert=True)
