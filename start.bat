@echo off
REM Скрипт для быстрого запуска через Docker Compose (Windows)

echo 🚀 Запуск транскрибатора через Docker...
echo.

REM Проверяем наличие Docker
where docker >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Docker не установлен. Установите Docker Desktop: https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

REM Определяем команду для docker compose
REM Новые версии Docker Desktop используют "docker compose" (без дефиса)
REM Старые версии используют "docker-compose" (с дефисом)
docker compose version >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    set DOCKER_COMPOSE_CMD=docker compose
    echo ✓ Используется: docker compose
) else (
    where docker-compose >nul 2>nul
    if %ERRORLEVEL% EQU 0 (
        set DOCKER_COMPOSE_CMD=docker-compose
        echo ✓ Используется: docker-compose
    ) else (
        echo ❌ docker-compose не найден.
        echo    Убедитесь, что Docker Desktop установлен и запущен
        echo    Или активируйте WSL интеграцию в настройках Docker Desktop
        pause
        exit /b 1
    )
)

REM Создаем необходимые папки
if not exist uploads mkdir uploads
if not exist outputs mkdir outputs

REM Запускаем контейнер
echo 📦 Сборка и запуск контейнера...
REM Указываем явное имя проекта для избежания ошибок
%DOCKER_COMPOSE_CMD% -p audio-transcriber up --build

echo.
echo ✅ Сервер запущен на http://localhost:5000
echo 📝 Откройте браузер и перейдите по адресу выше
pause

