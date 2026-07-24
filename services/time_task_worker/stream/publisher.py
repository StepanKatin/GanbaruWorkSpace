from redis.asyncio import Redis
from stream.contract import STREAM_TASK_DUE

async def publish_due_task(redis: Redis, fields: dict[str, str])->str:
    msg_id = await redis.xadd(
        STREAM_TASK_DUE, 
        fields,
        maxlen=10000,
        approximate=True,
    )
    return msg_id