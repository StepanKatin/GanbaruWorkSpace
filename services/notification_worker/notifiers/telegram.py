from aiogram import Bot
from core.config import settings
from notifiers.registry import register_notifier
from stream.contract import DueEvent
from bot.factory import make_bot

@register_notifier("telegram")
class TelegramNotifier:
    name = "telegram"

    def __init__(self) -> None:
        if not settings.BOT_TOKEN:
            raise RuntimeError("BOT_TOKEN is empty")
        self._bot = make_bot()
    
    async def send(self, event: DueEvent, user: dict) -> None:
        tg_id = user.get("tg_id")
        if not tg_id:
            print(f"[TG] skip: no tg_id for {user.get('login')}")
            return

        text = (
            f"Задача: {event.title}\n"
            f"Статус: {event.kind}\n"
            f"Срок: {event.due_at}"
        )
        await self._bot.send_message(chat_id=int(tg_id), text=text)
    
