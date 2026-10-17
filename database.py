import os
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from dotenv import load_dotenv
from sqlalchemy.pool import NullPool
from sqlalchemy.orm import DeclarativeBase

from fastapi import Depends

load_dotenv(".env") # Загружаем переменные окружения из файла .env

# Получаем путь из переменных окружения
DATABASE_URL = os.getenv("DATABASE_URL")

print("DEBUG URL:", DATABASE_URL)  # Выводим значение переменной окружения для отладки
# Создаем асинхронный движок
engine = create_async_engine(DATABASE_URL, echo=True, poolclass=NullPool)

# Создаем фабрику асинхронных сессий для работы с БД в роутах
async_session_maker = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

# Функция-зависимость (Dependency) для FastAPI
async def get_async_session():
    async with async_session_maker() as session:
        yield session
