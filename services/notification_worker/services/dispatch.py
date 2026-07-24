import httpx
from redis.asyncio import Redis

from core.config import settings
from notifiers.registry import get_enabled
import notifiers.console  # noqa: F401
import notifiers.telegram  # noqa: F401
from stream.contract import DueEvent

async def resolve_user(redis: Redis, unic_id: str) -> dict | None:
    cache_key = f"user:{unic_id}"
    raw = await redis.get(cache_key)
    if raw:
        import json
        return json.loads(raw)
    
    url = f"{settings.MAIN_PANEL_URL.rstrip('/')}/internal/users/{unic_id}/cache/warm"
    async with httpx.AsyncClient(timeout=10.0, trust_env=False) as client:
        r = await client.post(url, headers={"X-Internal-Secret": settings.INTERNAL_API_SECRET})
        if r.status_code == 404:
            return None
        r.raise_for_status()
        return r.json()

async def dispatch(redis: Redis, event: DueEvent) -> None:
    sent_key = f"notif:sent:{event.event_id}"
    if not await redis.set(sent_key, "1", nx=True, ex=60 * 60 * 48):
        return  # уже отправляли
    
    user = await resolve_user(redis, event.unic_id)

    if user is None:
        print(f"[WARN] user not found: {event.unic_id}")
        return
    
    names = [n.strip() for n in settings.NOTIFIERS.split(",") if n.strip()]
    for notifier in get_enabled(names):
        await notifier.send(event, user)
