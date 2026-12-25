Website Template

Стартовый шаблон веб-приложения на Python с настроенной базой данных, миграциями, шаблонизацией и тестами для быстрого запуска новых проектов.

Структура проекта

• alembic/ — миграции базы данных
• models/ — модели SQLAlchemy
• schemas/ — Pydantic-схемы для валидации данных
• services/ — бизнес-логика приложения
• static/ — статические файлы (CSS, JS, изображения)
• templates/ — HTML-шаблоны
• tests/ — тесты (pytest)
• database.py — настройка подключения и сессий базы данных
• main.py — точка входа в приложение и настройка роутов

Быстрый старт


1. Клонирование репозитория

bash
git clone https://github.com/sad5x30/website_template.git
cd website_template
Используйте код с осторожностью.

2. Создание виртуального окружения и установка зависимостей

bash
python -m venv .venv
source .venv/bin/activate  # для Linux/macOS
.venv\Scripts\activate     # для Windows

pip install -r requirements.txt
Используйте код с осторожностью.

3. Настройка переменных окружения

Скопируйте файл .env.example в .env и заполните актуальными данными для подключения к базе данных и секретными ключами:
bash
cp .env.example .env
Используйте код с осторожностью.

4. Применение миграций

bash
alembic upgrade head
Используйте код с осторожностью.

5. Запуск приложения

bash
uvicorn main:app --reload
Используйте код с осторожностью.

Запуск тестов

bash
pytest
Используйте код с осторожностью.
