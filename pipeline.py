"""
Главный скрипт пайплайна для обработки аудио/видео:
1. Очистка аудио (опционально)
2. Транскрибация Whisper
3. Диаризация NeMo
4. Конвертация в TXT/MD
5. Саммаризация (опционально)
6. Сохранение в Obsidian (опционально)
"""
import os
import subprocess
import sys
from pathlib import Path


def run_pipeline(
    filepath,
    obsidian_vault=None,
    use_clean=True,
    do_summary=True,
    model="large-v3",
    language="ru",
    temperature="0",
    beam_size=None,
    condition=False,
    prompt="",
    max_speakers=12,
    ollama_model="gemma2:27b",
    ollama_url="http://localhost:11434"
):
    """
    Запускает полный пайплайн обработки аудио/видео.
    
    Args:
        filepath: путь к аудио/видео файлу
        obsidian_vault: путь к хранилищу Obsidian (если None, файлы сохраняются рядом с исходным файлом)
        use_clean: использовать ли очистку аудио
        do_summary: генерировать ли саммари
        model: модель Whisper
        language: язык аудио
        temperature: температура для Whisper
        beam_size: размер beam search для Whisper
        condition: использовать ли предыдущий текст как контекст
        prompt: начальный промпт для Whisper
        max_speakers: максимальное количество спикеров
        ollama_model: модель Ollama для саммаризации
        ollama_url: URL Ollama API
    """
    if not filepath or not os.path.exists(filepath):
        raise FileNotFoundError(f"Файл не найден: {filepath}")
    
    filepath = Path(filepath)
    base_name = filepath.stem
    base_dir = filepath.parent
    
    print("=" * 60)
    print(f"Обработка файла: {filepath.name}")
    print("=" * 60)
    
    # Шаг 1: Очистка аудио (опционально)
    if use_clean:
        print("\n[1/5] Очистка аудио...")
        cleaned_file = base_dir / f"{base_name}_cleaned.wav"
        try:
            subprocess.run(
                [sys.executable, "clean_audio.py", str(filepath), str(cleaned_file)],
                check=True
            )
            audio_file = cleaned_file
        except subprocess.CalledProcessError as e:
            print(f"Предупреждение: Ошибка при очистке аудио: {e}")
            print("Продолжаем с исходным файлом...")
            audio_file = filepath
    else:
        audio_file = filepath
    
    # Шаг 2: Транскрипция Whisper
    print("\n[2/5] Транскрибация Whisper...")
    cmd = [
        sys.executable, "transcribe.py",
        str(audio_file),
        "--lang", language,
        "--model", model,
        "--temperature", temperature,
    ]
    
    if beam_size:
        cmd += ["--beam_size", str(beam_size)]
    if condition:
        cmd.append("--condition")
    if prompt:
        cmd += ["--prompt", prompt]
    
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Ошибка при транскрибации: {e}", file=sys.stderr)
        raise
    
    # Шаг 3: Диаризация NeMo
    print("\n[3/5] Диаризация спикеров...")
    json_file = base_dir / f"{audio_file.stem}.json"
    
    if not json_file.exists():
        raise FileNotFoundError(f"JSON файл не найден: {json_file}")
    
    try:
        subprocess.run(
            [
                sys.executable, "diarize_nemo_auto.py",
                str(audio_file),
                str(json_file),
                str(max_speakers)
            ],
            check=True
        )
    except subprocess.CalledProcessError as e:
        print(f"Предупреждение: Ошибка при диаризации: {e}")
        print("Продолжаем без диаризации...")
    
    # Шаг 4: Конвертация в TXT / MD
    print("\n[4/5] Конвертация в TXT/Markdown...")
    tagged_json = base_dir / f"{audio_file.stem}_tagged.json"
    
    if tagged_json.exists():
        try:
            from convert_tagged_json_to_txt_md import convert_tagged_json_to_txt_md
            
            output_dir = None
            if obsidian_vault:
                # Создаем папку для транскрипций в Obsidian
                obsidian_path = Path(obsidian_vault)
                transcripts_dir = obsidian_path / "Транскрипции"
                transcripts_dir.mkdir(exist_ok=True)
                output_dir = transcripts_dir
            
            convert_tagged_json_to_txt_md(tagged_json, output_dir)
        except Exception as e:
            print(f"Предупреждение: Ошибка при конвертации: {e}")
    else:
        print("Предупреждение: Файл с диаризацией не найден, пропускаем конвертацию")
    
    # Шаг 5: Генерация саммари (опционально)
    if do_summary and tagged_json.exists():
        print("\n[5/5] Генерация саммари...")
        try:
            result = subprocess.run(
                [
                    sys.executable, "summarize_json.py",
                    str(tagged_json),
                    "--model", ollama_model,
                    "--ollama-url", ollama_url
                ],
                check=True,
                capture_output=True,
                text=True
            )
        except subprocess.CalledProcessError as e:
            print("⚠️  Саммаризация пропущена: Ollama недоступен")
            print("   (Это нормально, если Ollama не установлен или не запущен)")
            print("   Транскрипция и диаризация выполнены успешно ✓")
    elif do_summary:
        print("\n[5/5] Пропуск саммаризации (нет файла с диаризацией)")
    
    print("\n" + "=" * 60)
    print("✓ Пайплайн завершен!")
    print("=" * 60)
    
    # Выводим информацию о созданных файлах
    print("\nСозданные файлы:")
    for ext in [".json", "_tagged.json", ".txt", ".md", "_summary.md"]:
        file_path = base_dir / f"{audio_file.stem}{ext}"
        if file_path.exists():
            print(f"  - {file_path.name}")
    
    if obsidian_vault:
        obsidian_path = Path(obsidian_vault)
        transcripts_dir = obsidian_path / "Транскрипции"
        if transcripts_dir.exists():
            print(f"\nФайлы также сохранены в Obsidian: {transcripts_dir}")


if __name__ == "__main__":
    import argparse
    
    p = argparse.ArgumentParser(
        description="Пайплайн для обработки аудио/видео: транскрибация, диаризация, саммаризация"
    )
    
    p.add_argument("filepath", help="Путь к аудио- или видеофайлу")
    p.add_argument("--obsidian-vault", help="Путь к хранилищу Obsidian (опционально)")
    p.add_argument("--no-clean", action="store_true", help="Не очищать аудио")
    p.add_argument("--no-summary", action="store_true", help="Не генерировать саммари")
    p.add_argument("--model", default="large-v3", help="Модель Whisper (по умолчанию: large-v3)")
    p.add_argument("--lang", default="ru", help="Язык аудио (по умолчанию: ru)")
    p.add_argument("--temperature", type=float, default=0, help="Температура для Whisper")
    p.add_argument("--beam-size", type=int, help="Размер beam search для Whisper")
    p.add_argument("--condition", action="store_true", help="Использовать предыдущий текст как контекст")
    p.add_argument("--prompt", default="", help="Начальный промпт для Whisper")
    p.add_argument("--max-speakers", type=int, default=12, help="Максимальное количество спикеров")
    p.add_argument("--ollama-model", default="gemma2:27b", help="Модель Ollama для саммаризации")
    p.add_argument("--ollama-url", default="http://localhost:11434", help="URL Ollama API")
    
    args = p.parse_args()
    
    try:
        run_pipeline(
            args.filepath,
            obsidian_vault=args.obsidian_vault,
            use_clean=not args.no_clean,
            do_summary=not args.no_summary,
            model=args.model,
            language=args.lang,
            temperature=str(args.temperature),
            beam_size=args.beam_size,
            condition=args.condition,
            prompt=args.prompt,
            max_speakers=args.max_speakers,
            ollama_model=args.ollama_model,
            ollama_url=args.ollama_url
        )
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

