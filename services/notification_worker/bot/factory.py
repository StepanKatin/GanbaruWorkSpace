from aiogram import Bot
from aiogram.client.session.aiohttp import AiohttpSession
from core.config import settings

def make_bot() -> Bot:
    if settings.TELEGRAM_PROXY:
        session = AiohttpSession(proxy=settings.TELEGRAM_PROXY)
        return Bot(token=settings.BOT_TOKEN, session=session)
    return Bot(token=settings.BOT_TOKEN)
