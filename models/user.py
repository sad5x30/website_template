# models/user.py
from database import Base  # Импортируем ваш базовый класс из database.py
from fastapi_users.db import SQLAlchemyBaseUserTable
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column


class Users(SQLAlchemyBaseUserTable[int], Base):
    __tablename__ = "users"

    # --- Поля, которые FastAPI-Users УЖЕ добавляет автоматически под капотом: ---
    # email: Mapped[str] = mapped_column(String(length=320), unique=True, index=True, nullable=False)
    # hashed_password: Mapped[str] = mapped_column(String(length=1024), nullable=False)
    # is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    # is_superuser: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    # is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # --- Ваши кастомные поля (добавляем то, что нужно именно вашему проекту): ---
    id: Mapped[int] = mapped_column(primary_key=True)  # Явно указываем целочисленный ID
    username: Mapped[str] = mapped_column(String(length=50), unique=True, nullable=False)
