from notifiers.registry import register_notifier
from stream.contract import DueEvent

@register_notifier("console")
class ConsoleNotifier:
    name = "console"
    async def send(self, event: DueEvent, user: dict)-> None:
        print(
            f"[NOTIFY] kind={event.kind} title={event.title!r} "
            f"to={user.get('login')} tg_id={user.get('tg_id')} "
            f"due={event.due_at}"
        )



