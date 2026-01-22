"""
Скрипт для генерации саммари транскрипта с помощью Ollama и Gemma.
"""
import json
import sys
from pathlib import Path

try:
    import requests
except ImportError:
    print("Ошибка: Установите зависимости: pip install requests", file=sys.stderr)
    sys.exit(1)


def load_tagged_json(json_path):
    """
    Загружает размеченный JSON файл и форматирует текст для LLM.
    
    Args:
        json_path: путь к JSON файлу
    
    Returns:
        str: отформатированный текст транскрипта
    """
    with open(json_path, encoding="utf-8") as f:
        segments = json.load(f)
    
    # Форматируем текст с указанием спикеров
    lines = []
    for seg in segments:
        speaker = seg.get("speaker", "Unknown")
        text = seg.get("text", "").strip()
        if text:
            lines.append(f"[{speaker}]: {text}")
    
    return "\n".join(lines)


def summarize_with_ollama(text, model="gemma2:27b", max_chars=15000, ollama_url="http://localhost:11434"):
    """
    Генерирует саммари текста с помощью Ollama.
    
    Args:
        text: текст для саммаризации
        model: название модели в Ollama
        max_chars: максимальная длина текста для обработки
        ollama_url: URL Ollama API
    
    Returns:
        str: саммари текста
    """
    # Ограничиваем длину текста
    if len(text) > max_chars:
        text = text[:max_chars] + "\n\n[... текст обрезан ...]"
    
    # Системный промпт для структурированного саммари
    system_prompt = """Ты мой эффективный AI-ассистент по анализу стенограмм совещаний и лекций. 
Вот тебе текст разговора нескольких людей. Сделай из него структурированное саммари на русском языке. 
В саммари обязательно выдели следующие пункты (можно использовать маркированные списки):

1. Основные обсуждавшиеся темы или вопросы.
2. Ключевые аргументы, предложения или идеи, высказанные участниками (если были).
3. Принятые решения (если таковые были).
4. Поставленные задачи с указанием ответственных лиц (если это можно однозначно понять из текста).
5. Главные выводы или итоги обсуждения.

Форматируй ответ в Markdown."""
    
    user_prompt = f"Проанализируй следующую транскрипцию и создай структурированное саммари:\n\n{text}"
    
    # Формируем запрос к Ollama API
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "stream": False
    }
    
    print(f"Генерация саммари с помощью {model}...")
    print(f"Длина текста: {len(text)} символов")
    
    try:
        response = requests.post(
            f"{ollama_url}/api/chat",
            json=payload,
            timeout=300  # 5 минут таймаут
        )
        response.raise_for_status()
        
        result = response.json()
        summary = result.get("message", {}).get("content", "")
        
        if not summary:
            raise ValueError("Пустой ответ от Ollama")
        
        print("✓ Саммари сгенерировано")
        return summary
    
    except requests.exceptions.ConnectionError:
        print(f"⚠️  Ollama недоступен по адресу {ollama_url}", file=sys.stderr)
        print("   Саммаризация пропущена. Для использования саммари:", file=sys.stderr)
        print("   1. Установите Ollama: https://ollama.ai", file=sys.stderr)
        print("   2. Запустите: ollama serve", file=sys.stderr)
        print("   3. Загрузите модель: ollama run gemma2:27b", file=sys.stderr)
        sys.exit(0)  # Выходим без ошибки, так как это опциональная функция
    except requests.exceptions.Timeout:
        print("⚠️  Таймаут при ожидании ответа от Ollama", file=sys.stderr)
        print("   Саммаризация пропущена", file=sys.stderr)
        sys.exit(0)  # Выходим без ошибки
    except Exception as e:
        print(f"⚠️  Ошибка при запросе к Ollama: {e}", file=sys.stderr)
        print("   Саммаризация пропущена", file=sys.stderr)
        sys.exit(0)  # Выходим без ошибки


def save_summary(summary, json_path, output_path=None):
    """
    Сохраняет саммари в файл.
    
    Args:
        summary: текст саммари
        json_path: путь к исходному JSON файлу
        output_path: путь к выходному файлу (если None, создается автоматически)
    
    Returns:
        str: путь к сохраненному файлу
    """
    if output_path is None:
        base = Path(json_path).stem.replace("_tagged", "")
        output_path = Path(json_path).parent / f"{base}_summary.md"
    else:
        output_path = Path(output_path)
    
    # Создаем Markdown файл с саммари
    content = f"""# Саммари транскрипции

{summary}

---
*Сгенерировано автоматически*
"""
    
    output_path.write_text(content, encoding="utf-8")
    return str(output_path)


def summarize_json(json_path, model="gemma2:27b", max_chars=15000, ollama_url="http://localhost:11434", output_path=None):
    """
    Основная функция для саммаризации JSON файла с транскриптом.
    
    Args:
        json_path: путь к JSON файлу с размеченными сегментами
        model: название модели Ollama
        max_chars: максимальная длина текста для обработки
        ollama_url: URL Ollama API
        output_path: путь к выходному файлу
    
    Returns:
        str: путь к сохраненному файлу с саммари
    """
    json_path = Path(json_path)
    
    if not json_path.exists():
        raise FileNotFoundError(f"Файл не найден: {json_path}")
    
    # Загружаем и форматируем текст
    text = load_tagged_json(json_path)
    
    # Генерируем саммари
    summary = summarize_with_ollama(text, model, max_chars, ollama_url)
    
    # Сохраняем саммари
    summary_path = save_summary(summary, json_path, output_path)
    
    print(f"Саммари сохранено: {summary_path}")
    return summary_path


if __name__ == "__main__":
    import argparse
    
    p = argparse.ArgumentParser(description="Генерация саммари транскрипта с помощью Ollama")
    p.add_argument("json_file", help="Путь к JSON файлу с размеченными сегментами")
    p.add_argument("--model", default="gemma2:27b", 
                   help="Название модели Ollama (по умолчанию: gemma2:27b)")
    p.add_argument("--max-chars", type=int, default=15000,
                   help="Максимальная длина текста для обработки (по умолчанию: 15000)")
    p.add_argument("--ollama-url", default="http://localhost:11434",
                   help="URL Ollama API (по умолчанию: http://localhost:11434)")
    p.add_argument("--output", help="Путь к выходному файлу (по умолчанию: автоматически)")
    
    args = p.parse_args()
    
    try:
        summarize_json(
            args.json_file,
            model=args.model,
            max_chars=args.max_chars,
            ollama_url=args.ollama_url,
            output_path=args.output
        )
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

