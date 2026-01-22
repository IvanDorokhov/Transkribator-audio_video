"""
Скрипт для транскрибации аудио с помощью Whisper.
"""
import argparse
import json
import os
import sys
import time

try:
    import whisper
    import torch
except ImportError:
    print("Ошибка: Установите зависимости: pip install openai-whisper torch", file=sys.stderr)
    sys.exit(1)


def transcribe_audio(
    audio_path,
    model_name="large-v3",
    language="ru",
    temperature=0,
    beam_size=None,
    condition_on_previous_text=False,
    initial_prompt=""
):
    """
    Транскрибирует аудиофайл с помощью Whisper.
    
    Args:
        audio_path: путь к аудиофайлу
        model_name: название модели Whisper (tiny, base, small, medium, large-v3)
        language: язык аудио (ru, en, etc.)
        temperature: параметр случайности (0 для детерминированного результата)
        beam_size: размер beam search
        condition_on_previous_text: использовать ли предыдущий текст как контекст
        initial_prompt: вводная подсказка для модели
    
    Returns:
        dict: результат транскрибации
    """
    if not os.path.isfile(audio_path):
        raise FileNotFoundError(f"Файл не найден: {audio_path}")
    
    # Проверяет, доступна ли видеокарта CUDA (GPU)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    
    # Выводит на каком устройстве будет происходить транскрипция
    if device == "cuda":
        print(f"Устройство: {device.upper()} -- {torch.cuda.get_device_name(0)}")
    else:
        print(f"Устройство: {device.upper()} -- CPU")
    
    # Загружает модель на выбранное устройство
    print(f"Загрузка модели Whisper: {model_name}...")
    model = whisper.load_model(model_name, device=device)
    
    # Сообщение о старте и начало отсчёта времени
    print("Транскрибирование...")
    t0 = time.time()
    
    # Параметры для transcribe
    transcribe_kwargs = {
        "language": language,
        "temperature": temperature,
        "condition_on_previous_text": condition_on_previous_text,
    }
    
    if beam_size is not None:
        transcribe_kwargs["beam_size"] = beam_size
    
    if initial_prompt:
        transcribe_kwargs["initial_prompt"] = initial_prompt
    
    result = model.transcribe(audio_path, **transcribe_kwargs)
    
    # Показывает, сколько времени заняла транскрипция
    elapsed = time.time() - t0
    print(f"Транскрибация завершена за {round(elapsed, 2)} с")
    
    # Сохранение результата в JSON и TXT
    base = os.path.splitext(audio_path)[0]
    
    # Сохраняем сегменты в JSON
    json_path = base + ".json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result["segments"], f, ensure_ascii=False, indent=2)
    
    # Сохраняем полный текст в TXT
    txt_path = base + ".txt"
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(result["text"])
    
    print(f"Сохранено: {json_path}")
    print(f"Сохранено: {txt_path}")
    
    return result


if __name__ == "__main__":
    # Аргументы командной строки
    p = argparse.ArgumentParser(description="Транскрибация аудио с помощью Whisper")
    
    # Обязательный аргумент -- путь к файлу
    p.add_argument("path", help="Аудио- или видеофайл")
    
    # Необязательный аргумент --lang, по умолчанию -- русский
    p.add_argument("--lang", default="ru", help="Язык аудио (ru, en, etc.)")
    
    # Модель Whisper
    p.add_argument("--model", default="large-v3", 
                   help="Модель Whisper (tiny, base, small, medium, large-v3)")
    
    # Параметр случайности (температура) для модели
    p.add_argument("--temperature", type=float, default=0,
                   help="Температура для модели (влияет на вариативность результатов)")
    
    # Размер beam search
    p.add_argument("--beam_size", type=int, default=None,
                   help="Размер beam search (влияет на точность/варианты распознавания)")
    
    # Булев флаг: использовать ли предыдущий текст как контекст
    p.add_argument("--condition", action="store_true",
                   help="Использовать предыдущий текст как контекст при распознавании")
    
    # Необязательный текстовый ввод -- вводная для модели
    p.add_argument("--prompt", default="",
                   help="Вводная: тема, участники, термины...")
    
    # Парсит все аргументы из командной строки
    args = p.parse_args()
    
    try:
        transcribe_audio(
            args.path,
            model_name=args.model,
            language=args.lang,
            temperature=args.temperature,
            beam_size=args.beam_size,
            condition_on_previous_text=args.condition,
            initial_prompt=args.prompt
        )
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)

