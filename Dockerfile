# Используем официальный образ Python
FROM python:3.11-slim

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y \
    ffmpeg \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем файлы зависимостей
COPY requirements.txt .

# Устанавливаем Python зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Устанавливаем Flask отдельно (если не в requirements.txt)
RUN pip install --no-cache-dir flask

# Копируем весь код приложения (включая templates)
COPY . .

# Создаем необходимые директории
RUN mkdir -p uploads outputs

# Открываем порт для веб-сервера
EXPOSE 5000

# Запускаем приложение
CMD ["python", "app.py"]

