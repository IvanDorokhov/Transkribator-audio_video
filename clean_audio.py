"""
Скрипт для очистки аудио с помощью ffmpeg.
Удаляет паузы, преобразует в моно, понижает частоту до 16 кГц.
"""
import subprocess
import sys
import os
from pathlib import Path


def clean_audio(input_path, output_path=None):
    """
    Очищает аудиофайл: удаляет паузы, преобразует в моно, понижает частоту.
    
    Args:
        input_path: путь к входному аудиофайлу
        output_path: путь к выходному файлу (если None, добавляется _cleaned.wav)
    """
    input_path = Path(input_path)
    
    if not input_path.exists():
        raise FileNotFoundError(f"Файл не найден: {input_path}")
    
    if output_path is None:
        output_path = input_path.parent / f"{input_path.stem}_cleaned.wav"
    else:
        output_path = Path(output_path)
    
    print(f"Очистка аудио: {input_path.name} -> {output_path.name}")
    
    cmd = [
        "ffmpeg",
        "-i", str(input_path),
        "-ac", "1",              # преобразовать звук в моно (1 канал)
        "-ar", "16000",          # понизить частоту до 16 кГц
        "-af", "silenceremove=start_periods=1:start_silence=0.3:start_threshold=-35dB:detection=peak",
        "-y",                    # перезаписать выходной файл, если существует
        str(output_path)
    ]
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"✓ Аудио очищено: {output_path}")
        return str(output_path)
    except subprocess.CalledProcessError as e:
        print(f"Ошибка при очистке аудио: {e.stderr}", file=sys.stderr)
        raise
    except FileNotFoundError:
        print("Ошибка: ffmpeg не найден. Убедитесь, что ffmpeg установлен и доступен в PATH.", file=sys.stderr)
        raise


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python clean_audio.py <input_file> [output_file]")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    try:
        clean_audio(input_file, output_file)
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)

