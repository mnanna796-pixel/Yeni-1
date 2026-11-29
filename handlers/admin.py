from aiogram import types, F, Router
from aiogram.filters import Filter
from aiogram.fsm.context import FSMContext
import aiosqlite
from datetime import datetime

from config import DB_PATH, ADMIN_ID
from keyboards import admin_kb, admin_ad_confirm_kb
from states import AdminAddTask, AdminAddProduct, AdminBroadcast, AdminPromo

router = Router()

# --- ADMIN FİLTERİ ---
class IsAdmin(Filter):
    async def __call__(self, message: types.Message) -> bool:
        return message.from_user.id == ADMIN_ID

# --- ADMIN PANEL AÇILIŞI ---
@router.message(IsAdmin(), F.text == "⚙️ Admin Paneli")
async def open_admin(message: types.Message):
    await message.answer("🛡 **Xmarket Admin Panelinə Xoş Gəldiniz!**\nZəhmət olmasa bölmə seçin:", reply_markup=admin_kb(), parse_mode="Markdown")

@router.callback_query(F.data == "admin_close")
async def close_admin(callback: types.CallbackQuery):
    await callback.message.delete()
    await callback.answer("Admin panel bağlandı.")

# --- STATİSTİKA ---
@router.callback_query(F.data == "admin_stats")
async def admin_stats(callback: types.CallbackQuery):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM users") as c:
            total_users = (await c.fetchone())[0]
        async with db.execute("SELECT SUM(balance) FROM users") as c:
            total_balance = (await c.fetchone())[0] or 0
        async with db.execute("SELECT COUNT(*) FROM orders") as c:
            total_orders = (await c.fetchone())[0]
            
    text = (
        f"📊 **Statistika**\n\n"
        f"👥 Ümumi İstifadəçi: **{total_users}**\n"
        f"💰 Ümumi Balans: **{total_balance:.2f} Coin**\n"
        f"🛒 Ümumi Sifariş: **{total_orders}**"
    )
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=admin_kb())
    await callback.answer()

# --- MƏHSUL ƏLAVƏ ETMƏ ---
@router.callback_query(F.data == "admin_market")
async def add_product_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text("Məhsulun kateqoriyasını yazın (general / pubg / accounts):")
    await state.set_state(AdminAddProduct.category)
    await callback.answer()

@router.message(AdminAddProduct.category)
async def prod_cat(message: types.Message, state: FSMContext):
    await state.update_data(category=message.text.lower())
    await message.answer("Məhsulun adını yazın:")
    await state.set_state(AdminAddProduct.name)

@router.message(AdminAddProduct.name)
async def prod_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Məhsulun qiymətini yazın (Coin):")
    await state.set_state(AdminAddProduct.price)

@router.message(AdminAddProduct.price)
async def prod_price(message: types.Message, state: FSMContext):
    try:
        price = float(message.text)
    except ValueError:
        return await message.answer("Zəhmət olmasa rəqəm yazın.")
    await state.update_data(price=price)
    await message.answer("Məhsulun təsvirini yazın:")
    await state.set_state(AdminAddProduct.description)

@router.message(AdminAddProduct.description)
async def prod_desc(message: types.Message, state: FSMContext):
    data = await state.get_data()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO products (category, name, price, description) VALUES (?, ?, ?, ?)",
                         (data['category'], data['name'], data['price'], message.text))
        await db.commit()
    await message.answer("✅ Məhsul uğurla əlavə edildi!", reply_markup=admin_kb())
    await state.clear()

# --- KÜTLƏVİ MESAJ ---
@router.callback_query(F.data == "admin_broadcast")
async def broadcast_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text("Bütün istifadəçilərə göndəriləcək mesajı yazın:")
    await state.set_state(AdminBroadcast.message)
    await callback.answer()

@router.message(AdminBroadcast.message)
async def broadcast_send(message: types.Message, state: FSMContext):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT user_id FROM users") as cursor:
            users = await cursor.fetchall()
            
    count = 0
    for (uid,) in users:
        try:
            await message.copy_to(uid)
            count += 1
            import asyncio; await asyncio.sleep(0.05) # Limitə düşməmək üçün
        except: pass
        
    await message.answer(f"✅ Mesaj **{count}** istifadəçiyə göndərildi.", reply_markup=admin_kb())
    await state.clear()

# --- PROMO KOD YARATMA ---
@router.callback_query(F.data == "admin_promo")
async def promo_create_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.message.edit_text("Promo kodun adını yazın (məs: YENI2024):")
    await state.set_state(AdminPromo.code)
    await callback.answer()

@router.message(AdminPromo.code)
async def promo_code_set(message: types.Message, state: FSMContext):
    await state.update_data(code=message.text.upper())
    await message.answer("Veriləcək bonus miqdarını yazın (Coin):")
    await state.set_state(AdminPromo.amount)

@router.message(AdminPromo.amount)
async def promo_amount_set(message: types.Message, state: FSMContext):
    try:
        amount = float(message.text)
    except ValueError:
        return await message.answer("Rəqəm yazın.")
    await state.update_data(amount=amount)
    await message.answer("İstifadə limitini yazın (neçə nəfər istifadə edə bilər):")
    await state.set_state(AdminPromo.limit)

@router.message(AdminPromo.limit)
async def promo_limit_set(message: types.Message, state: FSMContext):
    try:
        limit = int(message.text)
    except ValueError:
        return await message.answer("Tam ədəd yazın.")
        
    data = await state.get_data()
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO promo_codes (code, amount, usage_limit) VALUES (?, ?, ?)",
                         (data['code'], data['amount'], limit))
        await db.commit()
    await message.answer(f"✅ Promo kod **{data['code']}** yaradıldı!", reply_markup=admin_kb())
    await state.clear()
