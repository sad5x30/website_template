import asyncio
from logging.config import fileConfig
# Использовали стандартный pathlib вместо anyio, так как alembic работает в синхронном потоке на старте
from pathlib import Path 
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

import os 
import sys
from dotenv import load_dotenv

# 1. Определяем корень проекта и добавляем его в пути Python
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

# 2. ПРИНУДИТЕЛЬНО загружаем .env файл из корня проекта
dotenv_path = BASE_DIR / ".env"
if dotenv_path.exists():
    load_dotenv(dotenv_path)
else:
    raise FileNotFoundError(f"Файл .env не найден по пути: {dotenv_path}")

# 3. ТОЛЬКО ТЕПЕРЬ импортируем модули вашего приложения
# Сначала загрузился .env, поэтому database.py успешно прочитает строку без ошибок!
import models  
from database import Base

# 4. Стандартная конфигурация Alembic
config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 5. Получаем URL базы данных
if os.getenv("TESTING") == "1":
    db_url = os.getenv("TEST_DATABASE_URL")
else:
    db_url = os.getenv("DATABASE_URL")

#$env:TESTING="1"; alembic upgrade head для тестовой базы данных

# Для асинхронного Alembic строка ОБЯЗАТЕЛЬНО должна содержать +asyncpg
#if "postgresql://" in db_url and "asyncpg" not in db_url:
    #db_url = db_url.replace("postgresql://", "postgresql+asyncpg://")

# Самое главное: передаем строку в настройки, откуда её будет читать async_engine_from_config
if db_url:
    config.set_main_option("sqlalchemy.url", db_url)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """In this scenario we need to create an Engine
    and associate a connection with the context.
    """
    # Этот метод берет настройки из config.get_section, куда мы выше успешно подставили url
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    # Запускаем асинхонный цикл миграций
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
