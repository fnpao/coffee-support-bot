# Чат-бот поддержки кофейни «CoffeeSupport»

## Установка и запуск
1. Активируйте виртуальное окружение и установите зависимости:
   `pip install -r requirements.txt`
2. Примените миграции базы данных:
   `alembic upgrade head`
3. Запустите сервер:
   `uvicorn app.main:app --reload`
4. Документация Swagger UI: `http://127.0.0`
5. Клиентская часть: откройте `frontend/index.html` через Live Server.

## Тестирование
`pytest`
