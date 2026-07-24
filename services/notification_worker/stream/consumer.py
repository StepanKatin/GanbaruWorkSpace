from redis.asyncio import Redis
from core.config import settings

async def ensure_group(redis: Redis) -> None:
    try:
        await redis.xgroup_create(settings.STREAM_NAME,
                                  settings.GROUP_NAME,
                                  id = "0",
                                  mkstream=True)
    except Exception as e:
        if "BUSYGROUP" not in str(e):
            raise
    
async def read_events(redis: Redis, count: int = 10, block_ms: int = 5000):
    return await redis.xreadgroup(
        groupname= settings.GROUP_NAME,
        consumername= settings.CONSUMER_NAME,
        streams= {settings.STREAM_NAME: ">"},
        count=count,
        block=block_ms
    )

async def ack(redis:Redis, msg_id: str) -> None:
    await redis.xack(settings.STREAM_NAME, settings.GROUP_NAME, msg_id)
    