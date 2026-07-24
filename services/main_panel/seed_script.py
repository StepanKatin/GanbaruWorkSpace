import asyncio
from pydantic import SecretStr
from sqlalchemy import select

from api.database import async_session_factory
from core.auth import hash_password
from models.user import User

ADMIN_LOGIN = "admin"
ADMIN_PASS = "password123ADMIN"
ADMIN_NAME = "Admin"
ADMIN_DEP = "IT"

async def main():
    async with async_session_factory() as db:
        exsts = (await db.execute(select(User).where(User.login == ADMIN_LOGIN))).scalar_one_or_none()

        if exsts:
            print("Admin already exists")
            return
        
        user = User(name=ADMIN_NAME,
            departament=ADMIN_DEP,
            role="admin",
            tg_id=None,
            login=ADMIN_LOGIN,
            password_hash=hash_password(SecretStr(ADMIN_PASS))
        )

        db.add(user)
        await db.commit()
        print(f"Admin created: {ADMIN_LOGIN}")
    
if __name__ == "__main__":
    asyncio.run(main())