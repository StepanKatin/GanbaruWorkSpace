from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.db_depends import get_async_db
from core.auth import hash_password, require_role
from models.user import User
from schemas.schemas import CreateUser, UserOut, UpdateUser
from uuid import UUID
from core.redis import cache_user, delete_cached_user

users_router = APIRouter(prefix="/users", tags=["Users"])

@users_router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(data: CreateUser,
                      db: AsyncSession = Depends(get_async_db),
                      _:User = Depends(require_role("admin")),):
    exist = await  db.execute(select(User).where(User.login == data.login))
    if exist.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Login already exists")
    
    user = User(
        name = data.name,
        departament = data.departament,
        role = data.role,
        tg_id = data.tg_id,
        login = data.login,
        password_hash = hash_password(data.password),
    )

    db.add(user)
    await db.commit()
    await db.refresh(user)
    await cache_user(user)
    return user


@users_router.get("", response_model=list[UserOut], status_code=status.HTTP_200_OK)
async def get_users(db: AsyncSession = Depends(get_async_db), _:User = Depends(require_role("admin"))) -> list:
    result = await db.execute(select(User))
    return result.scalars().all()



@users_router.get("/{unic_id}", response_model=UserOut, status_code=status.HTTP_200_OK)
async def get_user(unic_id:UUID, db: AsyncSession = Depends(get_async_db), _:User = Depends(require_role("admin"))):
    user = (await db.execute(select(User).where(User.unic_id == unic_id))).scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user  # response_model=UserOut хватит, руками UserOut(...) не собирать


@users_router.patch("/{unic_id}", response_model=UserOut, status_code=status.HTTP_200_OK)
async def update_user(unic_id:UUID, data:UpdateUser, db: AsyncSession=Depends(get_async_db), _:User = Depends(require_role("admin"))):
    user = (await db.execute(select(User).where(User.unic_id == unic_id))).scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    
    if data.departament is not None:
        user.departament = data.departament
    if data.role is not None:
        user.role = data.role
    if data.tg_id is not None:
        user.tg_id = data.tg_id
    if data.password is not None:
        user.password_hash = hash_password(data.password)
    
    await db.commit()
    await db.refresh(user)
    await cache_user(user)
    return user


@users_router.delete("/{unic_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(unic_id:UUID, db: AsyncSession = Depends(get_async_db), _:User = Depends(require_role("admin"))):
    user = (await db.execute(select(User).where(User.unic_id == unic_id))).scalar_one_or_none()

    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    await db.delete(user)
    await db.commit()
    await delete_cached_user(unic_id)

