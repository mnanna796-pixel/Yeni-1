from aiogram import types, F, Router
from aiogram.utils.keyboard import InlineKeyboardBuilder
import aiosqlite
from datetime import datetime

from config import DB_PATH, ADMIN_ID
from keyboards import market_kb, main_menu

router = Router()

# --- MARKETƏ GİRİŞ ---
@router.message(F.text == "🛒 Xmarket")
async def open_market(message: types.Message):
    await message.answer("🛍 **Xmarket**-ə xoş gəldiniz!\nZəhmət olmasa kateqoriya seçin:", reply_markup=market_kb(), parse_mode="Markdown")

# --- KATEQORİYA SEÇİMİ ---
@router.callback_query(F.data.startswith("cat_"))
async def show_products(callback: types.CallbackQuery):
    category = callback.data.split("_")[1]
    
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT id, name, price FROM products WHERE category = ?", (category,)) as cursor:
            products = await cursor.fetchall()
            
    if not products:
        await callback.answer("❌ Bu kateqoriyada hələ məhsul yoxdur.", show_alert=True)
        return

    builder = InlineKeyboardBuilder()
    for p in products:
        builder.row(types.InlineKeyboardButton(text=f"{p[1]} - {p[2]:.2f} Coin", callback_data=f"buy_{p[0]}"))
    builder.row(types.InlineKeyboardButton(text="🔙 Geri", callback_data="back_market"))
    
    await callback.message.edit_text("Məhsul seçin:", reply_markup=builder.as_markup())
    await callback.answer()

# --- GERİ QAYIT (MARKET) ---
@router.callback_query(F.data == "back_market")
async def back_market(callback: types.CallbackQuery):
    await callback.message.edit_text("🛍 **Xmarket**-ə xoş gəldiniz!\nZəhmət olmasa kateqoriya seçin:", reply_markup=market_kb(), parse_mode="Markdown")

# --- MƏHSUL ALIŞI ---
@router.callback_query(F.data.startswith("buy_"))
async def buy_product(callback: types.CallbackQuery):
    prod_id = int(callback.data.split("_")[1])
    
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT name, price, description FROM products WHERE id = ?", (prod_id,)) as cursor:
            prod = await cursor.fetchone()
            
        async with db.execute("SELECT balance FROM users WHERE user_id = ?", (callback.from_user.id,)) as cursor:
            bal = (await cursor.fetchone())[0]
            
        if bal >= prod[1]:
            # Balansdan çıx
            await db.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (prod[1], callback.from_user.id))
            # Sifarişi bazaya yaz
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            await db.execute("INSERT INTO orders (user_id, product_id, price, created_at) VALUES (?, ?, ?, ?)", 
                             (callback.from_user.id, prod_id, prod[1], now))
            await db.commit()
            
            await callback.message.edit_text(f"✅ **Uğurlu Alış!**\n\nMəhsul: {prod[0]}\nÖdənildi: {prod[1]} Coin\n\nMəlumat: {prod[2]}\n\nSifariş adminə göndərildi.")
            
            # Adminə bildiriş
            await callback.bot.send_message(ADMIN_ID, f"🔔 **Yeni Sifariş!**\nUser: {callback.from_user.full_name} (`{callback.from_user.id}`)\nMəhsul: {prod[0]}\nQiymət: {prod[1]} Coin", parse_mode="Markdown")
        else:
            await callback.answer("❌ Balansınız kifayət etmir!", show_alert=True)

# --- SİFARİŞLƏRİM ---
@router.callback_query(F.data == "my_orders")
async def my_orders(callback: types.CallbackQuery):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT p.name, o.price, o.status, o.created_at FROM orders o JOIN products p ON o.product_id = p.id WHERE o.user_id = ? ORDER BY o.id DESC LIMIT 5", (callback.from_user.id,)) as cursor:
            orders = await cursor.fetchall()
            
    if not orders:
        await callback.answer("Sifarişiniz yoxdur.", show_alert=True)
        return
        
    text = "🛍 **Son Sifarişləriniz:**\n\n"
    for o in orders:
        status = "⏳ Gözləmədə" if o[2] == "pending" else "✅ Təsdiqləndi"
        text += f"• {o[0]} | {o[1]} Coin | {status} | {o[3][:10]}\n"
        
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=market_kb())
