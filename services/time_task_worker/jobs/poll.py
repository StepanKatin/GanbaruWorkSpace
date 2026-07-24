from datetime import datetime, timedelta, timezone

from redis.asyncio import Redis

from core.config import settings
from nextcloud.client import DueItem, NextcloudClient
from stream.publisher import publish_due_task

def classify(item: DueItem, now: datetime) -> str | None:
    """Вернёт '1d' | '2h' | 'overdue' | None"""
    delta = item.due_at - now
    tol = timedelta(minutes=settings.THRESHOLD_TOLERANCE_MINUTES)

    if delta < timedelta(0):
        return "overdue"

    # окно вокруг порога, чтобы попасть между poll'ами
    t2h = timedelta(hours=settings.THRESHOLD_2H_HOURS)
    if abs(delta - t2h) <= tol or (timedelta(0) < delta <= t2h):
        # проще для MVP: due в ближайшие 2 часа → 2h
        return "2h"

    t1d = timedelta(hours=settings.THRESHOLD_1D_HOURS)
    # due в ближайшие сутки, но больше 2 часов
    if t2h < delta <= t1d:
        return "1d"

    return None


async def poll_once(redis: Redis, nc: NextcloudClient) -> list[str]:
    now = datetime.now(timezone.utc)
    items = await nc.fetch_due_items()
    published: list[str] = []

    for item in items:
        kind = classify(item, now)
        if kind is None:
            continue

        event_id = f"nextcloud:{item.nc_uid}:{kind}"
        dedup = f"tasks:published:{event_id}"
        if not await redis.set(dedup, "1", nx=True, ex=60 * 60 * 48):
            continue

        msg_id = await publish_due_task(redis, {
            "event_id": event_id,
            "unic_id": str(settings.DEFAULT_UNIC_ID),
            "title": item.title,
            "due_at": item.due_at.isoformat(),
            "source": "nextcloud",
            "nc_uid": item.nc_uid,
            "kind": kind,
        })
        published.append(str(msg_id))

    return published