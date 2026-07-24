from sqlalchemy import Uuid, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from api.database import Base
from uuid import UUID, uuid4
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True, index=True)
    unic_id: Mapped[UUID] = mapped_column(Uuid, default=uuid4, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    departament: Mapped[str] = mapped_column(String(100), nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    tg_id: Mapped[str] = mapped_column(String(100), nullable=True)
    login: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default= datetime.now, nullable=False)
