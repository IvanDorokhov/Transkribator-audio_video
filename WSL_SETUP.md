# Настройка Docker для WSL 2 (Windows)

Если вы используете WSL 2 на Windows и получаете ошибку о том, что `docker-compose` не найден, выполните следующие шаги:

## Решение проблемы

### Вариант 1: Активировать WSL интеграцию в Docker Desktop (рекомендуется)

1. **Откройте Docker Desktop**
2. Перейдите в **Settings** (Настройки)
3. Выберите **Resources** → **WSL Integration**
4. Включите интеграцию для вашего WSL дистрибутива
5. Нажмите **Apply & Restart**

После этого команды `docker` и `docker compose` будут доступны в WSL.

### Вариант 2: Использовать Windows напрямую

Вместо запуска через WSL, используйте PowerShell или CMD напрямую:

1. Откройте **PowerShell** или **CMD** (не WSL)
2. Перейдите в папку проекта:
   ```powershell
   cd C:\Users\Ivan\Desktop\Пайплайн
   ```
3. Запустите скрипт:
   ```cmd
   start.bat
   ```

Или используйте команду напрямую:
```cmd
docker compose up --build
```

### Вариант 3: Установить docker-compose в WSL

Если вы хотите использовать WSL, установите docker-compose:

```bash
# В WSL терминале
sudo apt update
sudo apt install docker-compose
```

Но лучше использовать Вариант 1 - это официальный способ работы Docker с WSL 2.

## Проверка установки

После настройки проверьте:

```bash
# В WSL
docker --version
docker compose version
```

Обе команды должны работать без ошибок.

## Запуск после настройки

После активации WSL интеграции:

```bash
# В WSL терминале
cd /mnt/c/Users/Ivan/Desktop/Пайплайн
./start.sh
```

Или используйте Windows напрямую:
```cmd
start.bat
```

