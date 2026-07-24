from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from api.db_depends import get_async_db
from core.auth import verify_internal_secret  
from core.redis import cache_user, get_cached_user
from models.user import User
from schemas.schemas import TelegramBindIn

internal_router = APIRouter(prefix="/internal",
                            tags=["internal"],
                            include_in_schema=False,
                            dependencies=[Depends(verify_internal_secret)],)


@internal_router.post("/users/{unic_id}/cache/warm")
async def warm_user_cache(unic_id:UUID, db: AsyncSession = Depends(get_async_db),):
    cached = await get_cached_user(unic_id)
    
    if cached:
        return cached
    
    user = (await db.execute(select(User).where(User.unic_id == unic_id))).scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    await cache_user(user)
    cached = await get_cached_user(unic_id)
    return cached

@internal_router.post("/telegram/bind")
async def bind_telegram(data: TelegramBindIn, db: AsyncSession = Depends(get_async_db),):
    user = (await db.execute(select(User).where(User.unic_id == data.unic_id))).scalar_one_or_none()

    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    user.tg_id = data.tg_id
    await db.commit()
    await db.refresh(user)
    await cache_user(user)
    return {"ok": True, "login": user.login, "tg_id": user.tg_id}

