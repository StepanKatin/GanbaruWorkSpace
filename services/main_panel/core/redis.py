import json
from uuid import UUID
from redis.asyncio import Redis
from core.config import settings
from models.user import User

redis_client: Redis | None = None

USER_CACHE_TTL = 60* 60 * 24

def user_cache_key(unic_id: UUID | str)->str:
    return f"user:{unic_id}"

async def init_redis() -> Redis:
    global redis_client
    redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)
    await redis_client.ping() #Нужно ли тут обработка ошибок?
    return redis_client

async def close_redis() -> None:
    global redis_client
    if redis_client:
        await redis_client.aclose()
        redis_client = None

def get_redis()->Redis:
    if redis_client is None:
        raise RuntimeError("Redis is not initialized")
    return redis_client

async def cache_user(user:User) -> None:
    payload = {
        "unic_id": str(user.unic_id),
        "login": user.login,
        "name": user.name,
        "role": user.role,
        "tg_id": user.tg_id,
        "departament": user.departament,
    }
    await get_redis().set(user_cache_key(user.unic_id),
        json.dumps(payload),
        ex=USER_CACHE_TTL,)
    
async def get_cached_user(unic_id: UUID | str) -> dict | None:
    raw = await get_redis().get(user_cache_key(unic_id))
    if raw:
        return json.loads(raw) 
    else:
        return None

async def delete_cached_user(unic_id: UUID | str) -> None:
    await get_redis().delete(user_cache_key(unic_id))
