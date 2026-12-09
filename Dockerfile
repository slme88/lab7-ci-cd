# Образ API для Docker Hub: slme88/my-app:latest
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app/backend/src

# Сначала зависимости — слой кэшируется между сборками
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Затем исходный код приложения
COPY backend/src ./backend/src

EXPOSE 8000

CMD ["python", "-m", "user_backend"]
