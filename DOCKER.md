# Запуск через Docker

## Быстрый старт

### Вариант 1: Docker Compose (рекомендуется)

1. **Соберите и запустите контейнер:**
   
   Для новых версий Docker Desktop (используется `docker compose` без дефиса):
   ```bash
   docker compose up --build
   ```
   
   Для старых версий (используется `docker-compose` с дефисом):
   ```bash
   docker-compose up --build
   ```
   
   Или просто используйте готовые скрипты:
   - Windows: `start.bat`
   - Linux/Mac: `./start.sh`

2. **Откройте в браузере:**
   ```
   http://localhost:5000
   ```

3. **Остановка:**
   ```bash
   docker-compose down
   ```

### Вариант 2: Docker команда (одна строка)

**Linux/Mac:**
```bash
docker build -t audio-transcriber . && docker run -p 5000:5000 -v $(pwd)/uploads:/app/uploads -v ${PWD}/outputs:/app/outputs audio-transcriber
```

**Windows PowerShell:**
```powershell
docker build -t audio-transcriber . ; docker run -p 5000:5000 -v ${PWD}/uploads:/app/uploads -v ${PWD}/outputs:/app/outputs audio-transcriber
```

**Windows CMD:**
```cmd
docker build -t audio-transcriber . && docker run -p 5000:5000 -v %CD%/uploads:/app/uploads -v %CD%/outputs:/app/outputs audio-transcriber
```

## Использование

1. Откройте `http://localhost:5000` в браузере
2. Перетащите аудио/видео файл в область загрузки
3. Настройте параметры (модель, язык и т.д.)
4. Нажмите "Начать обработку"
5. Дождитесь завершения (может занять несколько минут)
6. Скачайте результаты: транскрипцию и саммари

## Структура файлов

После запуска создаются папки:
- `uploads/` - загруженные файлы
- `outputs/` - результаты обработки

## Настройка ресурсов

В `docker-compose.yml` можно настроить ограничения памяти:
```yaml
deploy:
  resources:
    limits:
      memory: 8G  # Максимум памяти
    reservations:
      memory: 4G  # Минимум памяти
```

## Проблемы и решения

### Недостаточно памяти
- Уменьшите модель Whisper (medium вместо large-v3)
- Увеличьте лимиты памяти в docker-compose.yml

### Медленная обработка
- Используйте меньшую модель Whisper
- Убедитесь, что используется GPU (требует nvidia-docker)

### Порт занят
Измените порт в `docker-compose.yml`:
```yaml
ports:
  - "8080:5000"  # Внешний:внутренний
```

## GPU поддержка (опционально)

Для использования GPU нужен nvidia-docker:

1. Установите [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html)

2. Обновите `docker-compose.yml`:
```yaml
services:
  transcriber:
    # ... остальные настройки
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

3. Пересоберите:
```bash
docker-compose up --build
```

## Обновление

Для обновления кода:
```bash
docker-compose down
docker-compose up --build
```

## Логи

Просмотр логов:
```bash
docker-compose logs -f
```

## Очистка

Удаление контейнера и образов:
```bash
docker-compose down -v  # Удаляет также volumes
docker rmi audio-transcriber
```

