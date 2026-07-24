from aiogram import Router
from aiogram.filters import CommandStart, CommandObject
from aiogram.types import Message
import httpx
from uuid import UUID

from core.config import settings

router = Router()

@router.message(CommandStart())
async def on_start(message: Message, command: CommandObject):
    if not command.args:
        await message.answer("Открой ссылку привязки из панели (кнопка Telegram).")
        return

    try:
        unic_id = UUID(command.args)
    except ValueError:
        await message.answer("Некорректная ссылка привязки.")
        return
    
    payload = {"unic_id": str(unic_id), "tg_id": str(message.chat.id)}
    url = f"{settings.MAIN_PANEL_URL.rstrip('/')}/internal/telegram/bind"

    async with httpx.AsyncClient(timeout=10.0, trust_env=False) as client:
        r = await client.post(
            url,
            json=payload,
            headers={"X-Internal-Secret": settings.INTERNAL_API_SECRET},
        )
    if r.status_code == 404:
        await message.answer("Пользователь не найден.")
        return
    if r.status_code >= 400:
        await message.answer("Не удалось привязать. Попробуй позже.")
        print("bind failed", r.status_code, r.text)
        return
    
    await message.answer("Telegram успешно привязан. Уведомления о задачах будут приходить сюда.")

