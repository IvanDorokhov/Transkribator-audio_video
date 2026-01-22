"""
Пример использования пайплайна транскрибации.
Этот скрипт демонстрирует базовое использование всех компонентов.
"""
from pathlib import Path
from pipeline import run_pipeline


def example_basic():
    """Базовый пример использования."""
    # Замените на путь к вашему аудио/видео файлу
    audio_file = "example_audio.wav"
    
    if not Path(audio_file).exists():
        print(f"Файл {audio_file} не найден. Замените на реальный путь к аудиофайлу.")
        return
    
    # Запускаем пайплайн с базовыми настройками
    run_pipeline(
        filepath=audio_file,
        use_clean=True,
        do_summary=False,  # Отключаем саммари для быстрого теста
        model="medium",   # Используем среднюю модель для скорости
        language="ru"
    )


def example_with_obsidian():
    """Пример с сохранением в Obsidian."""
    audio_file = "example_audio.wav"
    obsidian_vault = "C:/Users/Имя/Documents/Obsidian Vault"  # Замените на ваш путь
    
    if not Path(audio_file).exists():
        print(f"Файл {audio_file} не найден.")
        return
    
    run_pipeline(
        filepath=audio_file,
        obsidian_vault=obsidian_vault,
        use_clean=True,
        do_summary=True,
        model="large-v3",
        language="ru",
        max_speakers=5
    )


def example_english():
    """Пример для английского языка."""
    audio_file = "example_audio.wav"
    
    if not Path(audio_file).exists():
        print(f"Файл {audio_file} не найден.")
        return
    
    run_pipeline(
        filepath=audio_file,
        use_clean=True,
        do_summary=True,
        model="large-v3",
        language="en",  # Английский язык
        prompt="This is a business meeting about project management."
    )


if __name__ == "__main__":
    print("Примеры использования пайплайна транскрибации")
    print("=" * 60)
    print("\n1. Базовый пример (без саммари):")
    print("   example_basic()")
    print("\n2. С сохранением в Obsidian:")
    print("   example_with_obsidian()")
    print("\n3. Для английского языка:")
    print("   example_english()")
    print("\n" + "=" * 60)
    print("\nРаскомментируйте нужный пример в коде и запустите скрипт.")
    
    # Раскомментируйте нужный пример:
    # example_basic()
    # example_with_obsidian()
    # example_english()

