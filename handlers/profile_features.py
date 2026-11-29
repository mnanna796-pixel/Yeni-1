from aiogram import types, F, Router
from aiogram.fsm.context import FSMContext
import aiosqlite
from datetime import datetime

from config import DB_PATH, ADMIN_ID, MIN_WITHDRAW, WITHDRAW_COMMISSION
from keyboards import profile_kb, main_menu
from states import PromoState, TransferState, WithdrawState

router = Router()

# --- PROMO KOD ---
@router.callback_query(F.data == "promo_code")
async def promo_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text("🎟 Promo kodu daxil edin:")
    await state.set_state(PromoState.code)

@router.message(PromoState.code)
async def promo_process(message: types.Message, state: FSMContext):
    code = message.text.strip()
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT id, amount, usage_limit, used_count, is_active FROM promo_codes WHERE code = ?", (code,)) as cursor:
            promo = await cursor.fetchone()
            
        if not promo or promo[4] == 0:
            await message.answer("❌ Belə bir promo kod yoxdur və ya deaktivdir.")
        elif promo[3] >= promo[2]:
            await message.answer("❌ Bu promo kodun istifadə limiti bitib.")
        else:
            # Balans artır və limiti bir vahid azalt
            await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (promo[1], message.from_user.id))
            await db.execute("UPDATE promo_codes SET used_count = used_count + 1 WHERE id = ?", (promo[0],))
            await db.commit()
            await message.answer(f"✅ Promo kod uğurla istifadə edildi!\nBalansınıza **{promo[1]} Coin** əlavə olundu.", parse_mode="Markdown")
            
    await state.clear()

# --- COIN TRANSFERİ ---
@router.callback_query(F.data == "transfer_coin")
async def transfer_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text("🔄 Köçürmək istədiyiniz istifadəçinin **ID**-sini yazın:")
    await state.set_state(TransferState.target_id)

@router.message(TransferState.target_id)
async def transfer_target(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        return await message.answer("❌ Zəhmət olmasa düzgün ID yazın (yalnız rəqəmlər).")
    await state.update_data(target_id=int(message.text))
    await message.answer("💸 Köçürmək istədiyiniz məbləği yazın (Coin):")
    await state.set_state(TransferState.amount)

@router.message(TransferState.amount)
async def transfer_amount(message: types.Message, state: FSMContext):
    try:
        amount = float(message.text)
        if amount <= 0: raise ValueError
    except ValueError:
        return await message.answer("❌ Zəhmət olmasa düzgün məbləğ yazın.")
        
    data = await state.get_data()
    target_id = data['target_id']
    
    if target_id == message.from_user.id:
        return await message.answer("❌ Özünüzə coin göndərə bilməzsiniz.")
        
    async with aiosqlite.connect(DB_PATH) as db:
        # Qəbul edən varmı?
        async with db.execute("SELECT user_id FROM users WHERE user_id = ?", (target_id,)) as cursor:
            if not await cursor.fetchone():
                return await message.answer("❌ Belə bir istifadəçi tapılmadı.")
                
        # Göndərənin balansı
        async with db.execute("SELECT balance FROM users WHERE user_id = ?", (message.from_user.id,)) as cursor:
            bal = (await cursor.fetchone())[0]
            if bal < amount:
                return await message.answer("❌ Balansınız kifayət etmir.")
                
        # Köçürməni həyata keçir (10% komissiya)
        commission = amount * 0.1
        final_amount = amount - commission
        
        await db.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (amount, message.from_user.id))
        await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (final_amount, target_id))
        await db.commit()
        
        await message.answer(f"✅ **Köçürmə Uğurlu!**\n\nGöndərildi: {amount} Coin\nKomissiya (10%): {commission:.2f} Coin\nQəbul edənə çatdı: {final_amount:.2f} Coin", parse_mode="Markdown")
        try:
            await message.bot.send_message(target_id, f"💸 Sizə **{final_amount:.2f} Coin** gəldi!", parse_mode="Markdown")
        except: pass
        
    await state.clear()

# --- LİDERLƏR CƏDVƏLİ ---
@router.callback_query(F.data == "leaderboard")
async def leaderboard(callback: types.CallbackQuery):
    async with aiosqlite.connect(DB_PATH) as db:
        # Top Balans
        async with db.execute("SELECT full_name, balance FROM users ORDER BY balance DESC LIMIT 5") as cursor:
            top_bal = await cursor.fetchall()
            
        # Top Referal
        async with db.execute("SELECT full_name, referal_count FROM users ORDER BY referal_count DESC LIMIT 5") as cursor:
            top_ref = await cursor.fetchall()
            
    text = "📈 **Liderlər Cədvəli**\n\n💰 **Ən Zenginlər:**\n"
    for i, u in enumerate(top_bal, 1):
        text += f"{i}. {u[0]} - {u[1]:.2f} Coin\n"
        
    text += "\n👥 **Ən Çox Referal Toplayanlar:**\n"
    for i, u in enumerate(top_ref, 1):
        text += f"{i}. {u[0]} - {u[1]} nəfər\n"
        
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=profile_kb())

# --- PUL ÇIXARIŞI ---
@router.callback_query(F.data == "withdraw")
async def withdraw_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text(f"💸 Çıxarmaq istədiyiniz məbləği yazın (Min: {MIN_WITHDRAW} Coin):")
    await state.set_state(WithdrawState.amount)

@router.message(WithdrawState.amount)
async def withdraw_process(message: types.Message, state: FSMContext):
    try:
        amount = float(message.text)
    except ValueError:
        return await message.answer("❌ Zəhmət olmasa rəqəm yazın.")
        
    if amount < MIN_WITHDRAW:
        return await message.answer(f"❌ Minimum çıxarış məbləği {MIN_WITHDRAW} Coin-dir.")
        
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT balance FROM users WHERE user_id = ?", (message.from_user.id,)) as cursor:
            bal = (await cursor.fetchone())[0]
            if bal < amount:
                return await message.answer("❌ Balansınız kifayət etmir.")
                
        # Sorğu yarat
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        await db.execute("INSERT INTO withdraw_requests (user_id, amount, created_at) VALUES (?, ?, ?)", (message.from_user.id, amount, now))
        # Balansı blokla (çıx)
        await db.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (amount, message.from_user.id))
        await db.commit()
        
        await message.answer("✅ Pul çıxarış sorğunuz qəbul edildi. Admin təsdiqindən sonra ödəniş ediləcək.")
        await message.bot.send_message(ADMIN_ID, f"💸 **Yeni Pul Çıxarış Sorğusu!**\nUser: {message.from_user.full_name} (`{message.from_user.id}`)\nMəbləğ: {amount} Coin", parse_mode="Markdown")
        
    await state.clear()
