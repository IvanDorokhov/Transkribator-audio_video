# Быстрый старт

## Минимальная установка

1. **Установите FFmpeg**
   - Windows: скачайте с [ffmpeg.org](https://ffmpeg.org/download.html) и добавьте в PATH
   - Проверьте: `ffmpeg -version`

2. **Установите Python зависимости**
   ```bash
   pip install -r requirements.txt
   ```

3. **Готово!** Теперь можно использовать пайплайн.

## Первое использование

### Простейший пример

```bash
python pipeline.py ваш_аудиофайл.wav
```

Это создаст:
- `ваш_аудиофайл.json` - JSON с транскрипцией
- `ваш_аудиофайл.txt` - текстовый файл
- `ваш_аудиофайл.md` - Markdown для Obsidian

### С сохранением в Obsidian

```bash
python pipeline.py ваш_аудиофайл.wav --obsidian-vault "C:/Users/Имя/Documents/Obsidian Vault"
```

Файлы будут автоматически сохранены в папку `Транскрипции` в вашем хранилище Obsidian.

### Без саммари (быстрее)

```bash
python pipeline.py ваш_аудиофайл.wav --no-summary
```

### Для английского языка

```bash
python pipeline.py audio.wav --lang en
```

## Рекомендации для первого запуска

1. **Начните с небольшого файла** (1-2 минуты) для теста
2. **Используйте модель `medium`** для баланса скорости и качества:
   ```bash
   python pipeline.py файл.wav --model medium
   ```
3. **Отключите саммари** для первого теста:
   ```bash
   python pipeline.py файл.wav --no-summary
   ```

## Поддержка форматов

Пайплайн поддерживает:
- Аудио: WAV, MP3, M4A, FLAC, OGG
- Видео: MP4, AVI, MKV и другие (извлекается аудиодорожка)

## Что дальше?

- Прочитайте полную документацию в [README.md](README.md)
- Посмотрите примеры в [example_usage.py](example_usage.py)
- Настройте параметры под свои нужды

## Проблемы?

1. Убедитесь, что FFmpeg установлен: `ffmpeg -version`
2. Проверьте, что все зависимости установлены: `pip list`
3. Для GPU ускорения установите PyTorch с CUDA поддержкой

