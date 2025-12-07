# Используем официальный облегчённый образ Python как базовый образ для сборки
FROM python:3.12-slim AS builder

# Отключаем кеш pip для уменьшения размера образа
ENV PIP_NO_CACHE_DIR=1

# Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# Копируем файл с зависимостями в контейнер
COPY requirements.txt .

# Устанавливаем зависимости Python в системный site-packages
RUN pip install -r requirements.txt

# Копируем исходный код приложения во внутреннюю директорию
COPY app.py .

# Начинаем второй stage для финального минимального runtime-образа
FROM python:3.12-slim

# Отключаем кеш pip и запись pyc-файлов
ENV PIP_NO_CACHE_DIR=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

# Создаём системного пользователя без shell для запуска приложения
RUN useradd -r -u 1000 appuser

# Устанавливаем рабочую директорию для приложения
WORKDIR /app

# Копируем установленные в первом stage библиотеки Python
COPY --from=builder /usr/local /usr/local

# Копируем исходный код приложения из первого stage
COPY --from=builder /app/app.py /app/app.py

# Открываем порт 8000 внутри контейнера (для gunicorn)
EXPOSE 8000

# Переключаемся на некорневого пользователя для безопасности
USER appuser

# Определяем команду по умолчанию: запускаем gunicorn, который слушает порт 8000
CMD ["gunicorn", "-b", "0.0.0.0:8000", "app:app"]
