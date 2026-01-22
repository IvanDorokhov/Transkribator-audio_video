# 🚀 Быстрый запуск

## Одна команда для запуска всего приложения

### Windows
**Используйте готовый скрипт:**
```cmd
start.bat
```

Или вручную (новые версии Docker Desktop):
```cmd
docker compose up --build
```

Старые версии:
```cmd
docker-compose up --build
```

### Linux/Mac
**Используйте готовый скрипт:**
```bash
chmod +x start.sh
./start.sh
```

Или вручную:
```bash
docker compose up --build
```

### Или используйте готовые скрипты:

**Windows:**
```cmd
start.bat
```

**Linux/Mac:**
```bash
chmod +x start.sh
./start.sh
```

## После запуска

1. Откройте браузер: **http://localhost:5000**
2. Перетащите аудио/видео файл
3. Нажмите "Начать обработку"
4. Скачайте результаты

## Остановка

Нажмите `Ctrl+C` в терминале или:
```bash
docker-compose down
```

## Требования

- Docker Desktop (Windows/Mac) или Docker (Linux)
- Минимум 4GB свободной RAM
- ~10GB свободного места на диске (для моделей Whisper)

## Первый запуск

При первом запуске Docker скачает образы и установит зависимости. Это может занять 10-20 минут.

Модели Whisper загружаются автоматически при первом использовании.

