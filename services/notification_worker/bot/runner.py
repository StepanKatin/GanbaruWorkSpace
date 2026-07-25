import asyncio
from aiogram import Bot, Dispatcher
from core.config import settings
from bot.handlers import router
from bot.factory import make_bot

async def run_bot():
    if not settings.BOT_TOKEN:
        print("BOT_TOKEN empty — bot polling disabled")
        return
    bot = make_bot()
    dp = Dispatcher()
    dp.include_router(router=router)
    print("telegram bot polling started")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
