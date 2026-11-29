from aiogram import types, F, Router
from aiogram.fsm.context import FSMContext
import aiosqlite
from datetime import datetime, timedelta

from config import DB_PATH, ADMIN_ID
from keyboards import main_menu, profile_kb
from states import SupportState

router = Router()

# --- BALANSIM ---
@router.message(F.text == "💰 Balansım")
async def balance_cmd(message: types.Message):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT balance, referal_count FROM users WHERE user_id = ?", (message.from_user.id,)) as cursor:
            data = await cursor.fetchone()
            if data:
                await message.answer(
                    f"💰 **Balansınız:** {data[0]:.2f} Coin\n"
                    f"👥 **Referallarınız:** {data[1]} nəfər\n\n"
                    f"Əlavə qazanmaq üçün tapşırıqları yerinə yetirin!",
                    parse_mode="Markdown"
                )

# --- GÜNDƏLİK BONUS ---
@router.message(F.text == "🎁 Gündəlik bonus")
async def bonus_cmd(message: types.Message):
    user_id = message.from_user.id
    now = datetime.now()
    
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT last_bonus FROM users WHERE user_id = ?", (user_id,)) as cursor:
            last_bonus = (await cursor.fetchone())[0]
            
            if last_bonus:
                last_time = datetime.strptime(last_bonus, "%Y-%m-%d %H:%M:%S")
                if now < last_time + timedelta(hours=24):
                    qalan = (last_time + timedelta(hours=24)) - now
                    saat = qalan.seconds // 3600
                    deq = (qalan.seconds % 3600) // 60
                    await message.answer(f"⏳ Bonusunuzu artıq almısınız. Növbəti bonus üçün: **{saat} saat {deq} dəqiqə** qalıb.", parse_mode="Markdown")
                    return
            
            # Bonus verilir
            new_time = now.strftime("%Y-%m-%d %H:%M:%S")
            await db.execute("UPDATE users SET balance = balance + 0.2, last_bonus = ? WHERE user_id = ?", (new_time, user_id))
            await db.commit()
            await message.answer("🎁 Təbriklər! Gündəlik bonusunuz (0.2 Coin) balansınıza əlavə edildi.")

# --- REFERAL SİSTEMİ ---
@router.message(F.text == "👥 Referal sistemi")
async def ref_cmd(message: types.Message):
    user_id = message.from_user.id
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT referal_count FROM users WHERE user_id = ?", (user_id,)) as cursor:
            ref_count = (await cursor.fetchone())[0]
    
    bot_info = await router.bot.get_me()
    link = f"https://t.me/{bot_info.username}?start=ref_{user_id}"
    
    text = (
        f"👥 **Referal Sisteminiz**\n\n"
        f"Sizin linkiniz:\n`{link}`\n\n"
        f"Dəvət etdiyiniz şəxs sayı: **{ref_count}**\n"
        f"Hər dəvət üçün: **0.5 Coin**"
    )
    await message.answer(text, parse_mode="Markdown")

# --- PROFİLİM ---
@router.message(F.text == "👤 Profilim")
async def profile_cmd(message: types.Message):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT reg_date, balance, referal_count, is_vip FROM users WHERE user_id = ?", (message.from_user.id,)) as cursor:
            data = await cursor.fetchone()
            vip_status = "✅ Aktiv" if data[3] == 1 else "❌ Yoxdur"
            
            await message.answer(
                f"👤 **Profil**\n\n"
                f"🆔 ID: `{message.from_user.id}`\n"
                f"📅 Qeydiyyat: {data[0]}\n"
                f"💰 Balans: {data[1]:.2f} Coin\n"
                f"👥 Referallar: {data[2]}\n"
                f"👑 VIP: {vip_status}",
                reply_markup=profile_kb(),
                parse_mode="Markdown"
            )

# --- GERİ QAYIT DÜYMƏSİ ---
@router.callback_query(F.data == "back_main")
async def back_main(callback: types.CallbackQuery):
    await callback.message.delete()
    await callback.message.answer("Əsas menyu:", reply_markup=main_menu(callback.from_user.id))

# --- DƏSTƏK XİDMƏTİ ---
@router.message(F.text == "💬 Dəstək")
async def support_cmd(message: types.Message, state: FSMContext):
    await message.answer("Zəhmət olmasa müraciətinizi yazın (mətn, şəkil və ya video):")
    await state.set_state(SupportState.message)

@router.message(SupportState.message)
async def process_support(message: types.Message, state: FSMContext):
    # Mesajı adminə yönləndir
    try:
        await message.forward(ADMIN_ID)
        await message.bot.send_message(ADMIN_ID, f"☝️ Yuxarıdakı müraciət **{message.from_user.full_name}** (`{message.from_user.id}`) tərəfindən göndərildi.", parse_mode="Markdown")
        await message.answer("✅ Müraciətiniz adminə göndərildi. Tezliklə cavab veriləcək.")
    except Exception:
        await message.answer("❌ Xəta baş verdi. Zəhmət olmasa sonra yenidən cəhd edin.")
    await state.clear()
