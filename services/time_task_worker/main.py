import asyncio
from redis.asyncio import Redis
from core.config import settings
from jobs.poll import poll_once
from nextcloud.client import NextcloudClient

async def main():
    redis = Redis.from_url(settings.REDIS_URL, decode_responses=True)
    nc = NextcloudClient()
    await redis.ping()
    print("time_task_worker started")
    try:
        while True:
            ids = await poll_once(redis, nc)
            print(f"published: {ids}")
            await asyncio.sleep(settings.POLL_INTERVAL_SEC)
    finally:
        await nc.aclose()
        await redis.aclose()

if __name__ == "__main__":
    asyncio.run(main())