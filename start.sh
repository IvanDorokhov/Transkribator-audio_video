#!/bin/bash
# Скрипт для быстрого запуска через Docker Compose

echo "🚀 Запуск транскрибатора через Docker..."
echo ""

# Проверяем наличие Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker не установлен. Установите Docker: https://www.docker.com/get-started"
    exit 1
fi

# Определяем команду для docker compose
# Новые версии Docker Desktop используют "docker compose" (без дефиса)
# Старые версии используют "docker-compose" (с дефисом)
if docker compose version &> /dev/null; then
    DOCKER_COMPOSE_CMD="docker compose"
    echo "✓ Используется: docker compose"
elif command -v docker-compose &> /dev/null; then
    DOCKER_COMPOSE_CMD="docker-compose"
    echo "✓ Используется: docker-compose"
else
    echo "❌ docker-compose не найден."
    echo ""
    echo "Решения:"
    echo "1. Активируйте WSL интеграцию в Docker Desktop:"
    echo "   Settings → Resources → WSL Integration"
    echo ""
    echo "2. Или используйте Windows напрямую (PowerShell/CMD):"
    echo "   start.bat"
    echo ""
    echo "3. Или установите docker-compose в WSL:"
    echo "   sudo apt install docker-compose"
    exit 1
fi

# Создаем необходимые папки
mkdir -p uploads outputs

# Запускаем контейнер
echo "📦 Сборка и запуск контейнера..."
# Указываем явное имя проекта для избежания ошибок
$DOCKER_COMPOSE_CMD -p audio-transcriber up --build

echo ""
echo "✅ Сервер запущен на http://localhost:5000"
echo "📝 Откройте браузер и перейдите по адресу выше"

