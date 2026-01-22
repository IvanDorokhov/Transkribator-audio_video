"""
Скрипт для конвертации размеченного JSON (с диаризацией) в TXT и Markdown форматы.
"""
import json
import sys
from pathlib import Path
from datetime import timedelta


def format_timestamp(seconds):
    """
    Форматирует время в читаемый формат MM:SS.
    
    Args:
        seconds: время в секундах
    
    Returns:
        str: отформатированное время
    """
    td = timedelta(seconds=int(seconds))
    total_seconds = int(td.total_seconds())
    minutes, seconds = divmod(total_seconds, 60)
    return f"{minutes:02d}:{seconds:02d}"


def convert_to_txt(tagged_segments, output_path=None):
    """
    Конвертирует размеченные сегменты в простой текстовый формат.
    
    Args:
        tagged_segments: список сегментов с метками спикеров
        output_path: путь к выходному файлу
    
    Returns:
        str: путь к сохраненному файлу
    """
    lines = []
    
    for seg in tagged_segments:
        speaker = seg.get("speaker", "Unknown")
        text = seg.get("text", "").strip()
        start = format_timestamp(seg.get("start", 0))
        
        if text:
            lines.append(f"[{start}] {speaker}: {text}")
    
    content = "\n".join(lines)
    
    if output_path is None:
        # Определяем путь на основе входного файла
        source_file = tagged_segments[0].get("_source_file", "output") if tagged_segments else "output"
        output_path = Path(source_file).with_suffix(".txt")
    
    output_path = Path(output_path)
    output_path.write_text(content, encoding="utf-8")
    
    return str(output_path)


def convert_to_markdown(tagged_segments, output_path=None, include_timestamps=True):
    """
    Конвертирует размеченные сегменты в Markdown формат для Obsidian.
    
    Args:
        tagged_segments: список сегментов с метками спикеров
        output_path: путь к выходному файлу
        include_timestamps: включать ли временные метки
    
    Returns:
        str: путь к сохраненному файлу
    """
    lines = []
    
    # Заголовок
    lines.append("# Транскрипция")
    lines.append("")
    
    current_speaker = None
    
    for seg in tagged_segments:
        speaker = seg.get("speaker", "Unknown")
        text = seg.get("text", "").strip()
        start = seg.get("start", 0)
        
        if not text:
            continue
        
        # Если спикер изменился, добавляем заголовок
        if speaker != current_speaker:
            if current_speaker is not None:
                lines.append("")  # Пустая строка между спикерами
            
            timestamp_str = f" `{format_timestamp(start)}`" if include_timestamps else ""
            lines.append(f"## {speaker}{timestamp_str}")
            lines.append("")
            current_speaker = speaker
        
        # Добавляем текст
        lines.append(text)
        lines.append("")
    
    content = "\n".join(lines)
    
    if output_path is None:
        # Определяем путь на основе входного файла
        source_file = tagged_segments[0].get("_source_file", "output") if tagged_segments else "output"
        output_path = Path(source_file).with_suffix(".md")
    
    output_path = Path(output_path)
    output_path.write_text(content, encoding="utf-8")
    
    return str(output_path)


def convert_tagged_json_to_txt_md(json_path, output_dir=None):
    """
    Конвертирует JSON файл с размеченными сегментами в TXT и Markdown.
    
    Args:
        json_path: путь к JSON файлу с размеченными сегментами
        output_dir: директория для сохранения (если None, используется директория JSON файла)
    
    Returns:
        tuple: (путь к TXT файлу, путь к MD файлу)
    """
    json_path = Path(json_path)
    
    if not json_path.exists():
        raise FileNotFoundError(f"Файл не найден: {json_path}")
    
    # Загружаем JSON
    with open(json_path, encoding="utf-8") as f:
        tagged_segments = json.load(f)
    
    # Добавляем информацию об источнике для определения путей
    for seg in tagged_segments:
        seg["_source_file"] = str(json_path)
    
    # Определяем директорию для сохранения
    if output_dir is None:
        output_dir = json_path.parent
    else:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
    
    # Базовое имя файла
    base_name = json_path.stem.replace("_tagged", "")
    
    # Конвертируем в TXT
    txt_path = output_dir / f"{base_name}.txt"
    convert_to_txt(tagged_segments, txt_path)
    print(f"Сохранено TXT: {txt_path}")
    
    # Конвертируем в Markdown
    md_path = output_dir / f"{base_name}.md"
    convert_to_markdown(tagged_segments, md_path, include_timestamps=True)
    print(f"Сохранено Markdown: {md_path}")
    
    return str(txt_path), str(md_path)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python convert_tagged_json_to_txt_md.py <tagged_json_file> [output_dir]")
        sys.exit(1)
    
    json_file = sys.argv[1]
    output_directory = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        txt_path, md_path = convert_tagged_json_to_txt_md(json_file, output_directory)
        print(f"\n✓ Конвертация завершена:")
        print(f"  TXT: {txt_path}")
        print(f"  MD:  {md_path}")
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

