FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Применяем миграции и запускаем бота. Если миграция упадёт — контейнер
# упадёт сразу же, а не после старта polling'а с несовместимой схемой БД.
CMD ["sh", "-c", "alembic upgrade head && python -m app.bot.main"]
