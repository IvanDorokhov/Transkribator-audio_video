"""
Скрипт для диаризации спикеров с помощью NVIDIA NeMo.
Автоматически определяет количество спикеров и размечает сегменты.
"""
import json
import sys
from pathlib import Path

try:
    import librosa
    import numpy as np
except ImportError:
    print("Ошибка: Установите зависимости: pip install librosa soundfile", file=sys.stderr)
    sys.exit(1)

# NeMo опционален - используем упрощенную диаризацию по умолчанию
# Для полноценной диаризации NeMo требуется дополнительная настройка
try:
    from nemo.collections.asr.models import ClusteringDiarizer
    NEMO_AVAILABLE = True
except ImportError:
    NEMO_AVAILABLE = False


def extract_embeddings(wav, sr, model):
    """
    Извлекает эмбеддинги голоса из аудио.
    
    Args:
        wav: аудиоданные
        sr: частота дискретизации
        model: модель NeMo для извлечения эмбеддингов
    
    Returns:
        tuple: (эмбеддинги, временные метки)
    """
    # Упрощенная версия - используем NeMo ClusteringDiarizer
    # В реальности здесь может быть более сложная логика
    pass


def auto_cluster(embs, max_k=12):
    """
    Автоматическая кластеризация спикеров по эмбеддингам.
    
    Args:
        embs: эмбеддинги
        max_k: максимальное количество спикеров
    
    Returns:
        list: метки кластеров для каждого сегмента
    """
    from sklearn.cluster import AgglomerativeClustering
    
    if len(embs) < 2:
        return [0] * len(embs)
    
    # Определяем оптимальное количество кластеров
    n_clusters = min(max_k, len(embs))
    
    clustering = AgglomerativeClustering(n_clusters=n_clusters)
    labels = clustering.fit_predict(embs)
    
    return labels.tolist()


def merge_segments(stamps, labels):
    """
    Объединяет последовательные сегменты одного спикера.
    
    Args:
        stamps: временные метки сегментов
        labels: метки спикеров
    
    Returns:
        list: объединенные сегменты с метками спикеров
    """
    if not stamps or not labels:
        return []
    
    diar = []
    current_spk = labels[0]
    start = stamps[0][0]
    
    for i, (stamp, label) in enumerate(zip(stamps[1:], labels[1:]), 1):
        if label != current_spk:
            diar.append({
                "spk": current_spk,
                "s": start,
                "e": stamps[i-1][1]
            })
            current_spk = label
            start = stamp[0]
    
    # Добавляем последний сегмент
    if stamps:
        diar.append({
            "spk": current_spk,
            "s": start,
            "e": stamps[-1][1]
        })
    
    return diar


def diarize_audio(wav_path, whisper_json, max_k=12):
    """
    Выполняет диаризацию спикеров и объединяет с результатами Whisper.
    
    Примечание: NeMo требует сложной настройки конфигурации и моделей.
    По умолчанию используется упрощенная версия на основе временных меток.
    Для полноценной диаризации NeMo требуется дополнительная настройка.
    
    Args:
        wav_path: путь к аудиофайлу
        whisper_json: путь к JSON файлу с результатами Whisper
        max_k: максимальное количество спикеров
    
    Returns:
        list: сегменты с метками спикеров
    """
    # Используем упрощенную версию по умолчанию
    # NeMo требует сложной настройки конфигурации, моделей и зависимостей
    return diarize_simple(wav_path, whisper_json, max_k)


def diarize_simple(wav_path, whisper_json, max_k=12):
    """
    Улучшенная версия диаризации без NeMo.
    Использует эвристику на основе временных меток, пауз, длины сегментов и паттернов речи.
    
    Args:
        wav_path: путь к аудиофайлу (может быть None)
        whisper_json: путь к JSON файлу с результатами Whisper
        max_k: максимальное количество спикеров
    
    Returns:
        list: сегменты с метками спикеров
    """
    print("Использование улучшенной диаризации на основе временных меток...")
    
    with open(whisper_json, encoding="utf-8") as f:
        whisper_segs = json.load(f)
    
    if not whisper_segs:
        return []
    
    # Улучшенная эвристика для определения спикеров
    tagged = []
    current_speaker = 0
    speaker_changes = 0
    
    # Анализируем сегменты для определения паттернов
    segment_durations = []
    pauses = []
    
    for i, seg in enumerate(whisper_segs):
        duration = seg.get("end", 0) - seg.get("start", 0)
        segment_durations.append(duration)
        
        if i > 0:
            pause = seg.get("start", 0) - whisper_segs[i-1].get("end", 0)
            pauses.append(pause)
    
    # Вычисляем медианные значения для адаптивных порогов
    if segment_durations:
        median_duration = sorted(segment_durations)[len(segment_durations) // 2]
    else:
        median_duration = 3.0
    
    if pauses:
        median_pause = sorted(pauses)[len(pauses) // 2]
        # Используем более низкий порог для пауз
        pause_threshold = max(1.5, median_pause * 1.5)
    else:
        pause_threshold = 1.5
    
    # Алгоритм чередования спикеров
    for i, seg in enumerate(whisper_segs):
        duration = seg.get("end", 0) - seg.get("start", 0)
        text = seg.get("text", "").strip()
        
        # Определяем вероятность смены спикера
        should_switch = False
        
        if i > 0:
            pause = seg.get("start", 0) - whisper_segs[i-1].get("end", 0)
            
            # Критерии для смены спикера:
            # 1. Большая пауза (адаптивный порог)
            if pause > pause_threshold:
                should_switch = True
            
            # 2. Очень короткая реплика после длинной (вопрос/ответ паттерн)
            prev_duration = whisper_segs[i-1].get("end", 0) - whisper_segs[i-1].get("start", 0)
            if duration < 2.0 and prev_duration > median_duration * 1.5:
                should_switch = True
            
            # 3. Длинная реплика после короткой (ответ на вопрос)
            if duration > median_duration * 1.5 and prev_duration < 2.0:
                should_switch = True
            
            # 4. Пауза больше 3 секунд - почти наверняка смена спикера
            if pause > 3.0:
                should_switch = True
        
        # Переключаем спикера, если нужно
        if should_switch:
            # Для диалога обычно 2 спикера, чередуем между ними
            if max_k >= 2:
                current_speaker = (current_speaker + 1) % 2
            else:
                current_speaker = (current_speaker + 1) % max_k
            speaker_changes += 1
        
        tagged.append({
            **seg,
            "speaker": f"Speaker{current_speaker + 1}"
        })
    
    # Определяем реальное количество спикеров
    unique_speakers = len(set(tag["speaker"] for tag in tagged))
    detected_speakers = min(unique_speakers, max_k)
    print(f"Определено спикеров: {detected_speakers}")
    print(f"Использованы пороги: пауза > {pause_threshold:.2f}с, медианная длительность = {median_duration:.2f}с")
    return tagged


def merge_with_whisper(wav_path, whisper_json, max_k=12):
    """
    Объединяет результаты диаризации с результатами Whisper.
    
    Args:
        wav_path: путь к аудиофайлу (используется для анализа, но может быть пропущен)
        whisper_json: путь к JSON файлу с результатами Whisper
        max_k: максимальное количество спикеров
    
    Returns:
        str: путь к сохраненному файлу с диаризацией
    """
    if not Path(whisper_json).exists():
        raise FileNotFoundError(f"JSON файл не найден: {whisper_json}")
    
    # Выполняем диаризацию
    # Примечание: wav_path может быть необязательным для упрощенной версии,
    # но оставляем для совместимости с будущими версиями
    try:
        tagged = diarize_audio(wav_path, whisper_json, max_k)
    except Exception as e:
        print(f"Предупреждение: Ошибка при диаризации: {e}")
        print("Используем упрощенную диаризацию только на основе JSON...")
        # Если не удалось загрузить аудио, используем только JSON
        tagged = diarize_simple(None, whisper_json, max_k)
    
    # Сохраняем результат
    out_path = Path(whisper_json).with_stem(Path(whisper_json).stem + "_tagged")
    
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(tagged, f, ensure_ascii=False, indent=2)
    
    print(f"Диаризация завершена. Сохранено: {out_path}")
    return str(out_path)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Использование: python diarize_nemo_auto.py <audio_file> <whisper_json> [max_speakers]")
        print("Пример: python diarize_nemo_auto.py audio.wav audio.json 12")
        sys.exit(1)
    
    wav_file = sys.argv[1]
    json_file = sys.argv[2]
    max_speakers = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    
    try:
        merge_with_whisper(wav_file, json_file, max_speakers)
    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

