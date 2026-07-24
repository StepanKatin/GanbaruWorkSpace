import bcrypt
import jwt
from jwt.exceptions import InvalidTokenError
from core.config import settings
from datetime import datetime, timedelta, timezone
from pydantic import SecretStr

from fastapi import status, HTTPException, Depends, Cookie, Header
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from api.db_depends import get_async_db
from models.user import User
from uuid import UUID
from typing import Callable


def hash_password(password:SecretStr)->str:
    # bcrypt ждёт bytes → на выходе строка для БД
    plain = password.get_secret_value()
    return bcrypt.hashpw(password=plain.encode("utf-8"), salt=bcrypt.gensalt()).decode("utf-8")

def verify_password(plain: SecretStr, hashed:str)->bool:
    #Сравниваем строку которая пришла и та что была в базе
    password = plain.get_secret_value()
    return bcrypt.checkpw(password=password.encode("utf-8"), hashed_password=hashed.encode("utf-8"))

def create_access_token(data:dict)->str:
    payload = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload["exp"] = expire
    return jwt.encode(payload=payload, key=settings.SECRET_KEY,algorithm=settings.ALGORITHM)

def decode_access_token(token:str)->dict:
    # если токен битый/просрочен — jwt выбросит ошибку, её потом ловишь в Depends и отдаёшь 401
    return jwt.decode(token, key= settings.SECRET_KEY, algorithms=[settings.ALGORITHM])


async def get_current_user(db: AsyncSession = Depends(get_async_db),
                           access_token: str | None = Cookie(default=None, alias=settings.COOKIE_NAME),
                           )-> User:
    if not access_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    
    try:
        payload = decode_access_token(access_token)
        user_uuid = UUID(payload["sub"])
    except (InvalidTokenError, KeyError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    result = await db.execute(select(User).where(User.unic_id == user_uuid))
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    return user

def require_role(*roles:str)->Callable:
    async def checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail= "Forbitten")
        return current_user
    return checker


async def verify_internal_secret(x_internal_secret: str | None = Header(default=None),) -> None:
    if not x_internal_secret or x_internal_secret != settings.INTERNAL_API_SECRET:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    

