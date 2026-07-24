from fastapi import APIRouter, status, HTTPException, Response, Depends
from schemas.schemas import UserOut, LogIn, TelegramLinkOut
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from api.db_depends import get_async_db
from core.auth import verify_password, create_access_token, get_current_user
from core.config import settings
from models.user import User
from core.redis import cache_user

auth_router = APIRouter(prefix="/auth", tags=["Authentification"])



@auth_router.post('/login', response_model=UserOut, status_code=status.HTTP_200_OK)
async def user_login(data: LogIn, response: Response, db: AsyncSession = Depends(get_async_db)):
    result = await db.execute(select(User).where(User.login == data.login))
    user = result.scalar_one_or_none()

    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid password or login")
    
    token = create_access_token({
        "sub": str(user.unic_id),
        "role": user.role,
    })

    response.set_cookie(
        key=settings.COOKIE_NAME,
        value=token,
        httponly= True,
        secure=settings.COOKIE_SECURE,
        samesite=settings.COOKIE_SAMESITE,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES*60 #перевод в секунды
    )
    await cache_user(user)
    return user


@auth_router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response):
    response.delete_cookie(key=settings.COOKIE_NAME)

@auth_router.get("/me", response_model=UserOut)
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@auth_router.get("/telegram-link", response_model=TelegramLinkOut)
async def telegram_link(current_user: User = Depends(get_current_user)):
    if not settings.TELEGRAM_BOT_USERNAME:
        raise HTTPException(status_code=500, detail="TELEGRAM_BOT_USERNAME not set")
    # start payload: только unic_id (для Telegram допустимы буквы/цифры/_/- )
    url = f"https://t.me/{settings.TELEGRAM_BOT_USERNAME}?start={current_user.unic_id}"
    return TelegramLinkOut(bot_url=url, unic_id=current_user.unic_id)
