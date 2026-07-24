import asyncio
from redis.asyncio import Redis
from redis.exceptions import TimeoutError as RedisTimeoutError
from core.config import settings
from stream.consumer import ensure_group, read_events, ack
from stream.contract import parse_message
from services.dispatch import dispatch
from bot.runner import run_bot


async def consume_stream():

    redis = Redis.from_url(settings.REDIS_URL,
                           decode_responses=True,
                           socket_connect_timeout=5,
                           socket_timeout=None,
                           )
    await redis.ping()
    await ensure_group(redis)

    print("notification_worker started")

    try:
        while True:
            try:
                resp = await read_events(redis)
            except RedisTimeoutError:
                continue
            if not resp:
                continue
            for _stream, messages in resp:
                for msg_id, fields in messages:
                    event = parse_message(msg_id, fields)
                    await dispatch(redis, event)
                    await ack(redis, msg_id)
    finally:
        await redis.aclose()

async def main():
    await asyncio.gather(
        consume_stream(),
        run_bot()
    )

if __name__ == "__main__":
    asyncio.run(main())