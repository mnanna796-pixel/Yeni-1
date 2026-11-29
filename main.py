import asyncio
import logging
import os
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import BOT_TOKEN
from database import init_db
from handlers import start, user_menu, market, profile_features, admin

logging.basicConfig(level=logging.INFO)

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# Routerləri qoşuruq
dp.include_router(start.router)
dp.include_router(user_menu.router)
dp.include_router(market.router)
dp.include_router(profile_features.router)
dp.include_router(admin.router)

# --- RENDER ÜÇÜN VEB SERVER ---
async def web_server():
    app = web.Application()
    app.router.add_get("/", lambda r: web.Response(text="Bot işləyir!"))
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", 8080))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

async def main():
    await init_db()
    await web_server()
    print("✅ Bot və Veb Server işə düşdü...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
