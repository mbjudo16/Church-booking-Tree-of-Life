# Church Booking — Telegram WebApp (Local bundle)

**Церковь «Дерево Жизни»**

В этом архиве — готовый локальный проект (backend + WebApp frontend) для бронирования помещений.
**ВАЖНО**: токен бота (BOT_TOKEN) НЕ включён в репозиторий. Используй переменные окружения или .env файл.

## Что в архиве
- backend/app/main.py — FastAPI приложение
- backend/app/db.py — подключение к БД (SQLite по умолчанию)
- backend/app/models.py — SQLAlchemy модели
- backend/app/schemas.py — pydantic схемы
- backend/app/telegram_auth.py — валидация initData (базовая)
- backend/app/requirements.txt — зависимости
- backend/app/static/index.html — WebApp frontend (встроено)
- .env.example — пример переменных окружения
- run_local.sh — скрипт для запуска локально (Unix)
