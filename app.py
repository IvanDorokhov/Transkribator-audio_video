"""
Flask веб-приложение для транскрибации аудио/видео.
"""
import os
import json
import uuid
import shutil
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import subprocess
import sys

from pipeline import run_pipeline

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024 * 1024  # 2GB максимум
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

# Создаем папки для загрузок и результатов
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

# Разрешенные расширения файлов
ALLOWED_EXTENSIONS = {
    'wav', 'mp3', 'm4a', 'flac', 'ogg', 'mp4', 'avi', 'mkv', 'mov', 'webm'
}


def allowed_file(filename):
    """Проверяет, разрешен ли формат файла."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Главная страница."""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    """Обработка загрузки файла и запуск пайплайна."""
    if 'file' not in request.files:
        return jsonify({'error': 'Файл не найден'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Файл не выбран'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Неподдерживаемый формат файла'}), 400
    
    # Получаем параметры из запроса
    use_clean = request.form.get('use_clean', 'true').lower() == 'true'
    do_summary = request.form.get('do_summary', 'true').lower() == 'true'
    model = request.form.get('model', 'large-v3')
    language = request.form.get('language', 'ru')
    max_speakers = int(request.form.get('max_speakers', '12'))
    
    # Генерируем уникальный ID для задачи
    task_id = str(uuid.uuid4())
    
    # Сохраняем файл
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], f"{task_id}_{filename}")
    file.save(filepath)
    
    try:
        # Запускаем пайплайн в фоновом режиме
        output_dir = os.path.join(app.config['OUTPUT_FOLDER'], task_id)
        os.makedirs(output_dir, exist_ok=True)
        
        # Запускаем обработку
        run_pipeline(
            filepath=filepath,
            obsidian_vault=None,  # Не используем Obsidian в веб-версии
            use_clean=use_clean,
            do_summary=do_summary,
            model=model,
            language=language,
            max_speakers=max_speakers,
            ollama_model="gemma2:27b",
            ollama_url="http://localhost:11434"
        )
        
        # Ищем созданные файлы
        # Whisper создает файлы рядом с исходным файлом
        base_dir = Path(filepath).parent
        original_stem = Path(filepath).stem
        
        # Ищем файлы результатов - используем более надежный поиск
        txt_file = None
        md_file = None
        summary_file = None
        json_file = None
        
        # Ищем все файлы, которые начинаются с original_stem
        # Это более надежный способ, так как имена могут варьироваться
        for file_path in base_dir.glob(f"{original_stem}*"):
            if not file_path.is_file():
                continue
            
            file_str = str(file_path.name)
            
            # Ищем TXT файл (но не _tagged)
            if file_path.suffix == '.txt' and '_tagged' not in file_str and txt_file is None:
                txt_file = file_path
            
            # Ищем MD файл (но не _summary и не _tagged)
            elif file_path.suffix == '.md' and '_summary' not in file_str and '_tagged' not in file_str and md_file is None:
                md_file = file_path
            
            # Ищем summary файл
            elif '_summary.md' in file_str and summary_file is None:
                summary_file = file_path
            
            # Ищем tagged JSON файл
            elif '_tagged.json' in file_str and json_file is None:
                json_file = file_path
        
        # Если не нашли, пробуем альтернативные варианты
        if not txt_file:
            # Пробуем найти любой .txt файл, который содержит task_id
            for file_path in base_dir.glob(f"{task_id}*.txt"):
                if '_tagged' not in str(file_path.name):
                    txt_file = file_path
                    break
        
        if not md_file:
            # Пробуем найти любой .md файл, который содержит task_id
            for file_path in base_dir.glob(f"{task_id}*.md"):
                if '_summary' not in str(file_path.name) and '_tagged' not in str(file_path.name):
                    md_file = file_path
                    break
        
        # Копируем файлы в output_dir
        results = {}
        if txt_file and txt_file.exists():
            dest = Path(output_dir) / txt_file.name
            shutil.copy2(txt_file, dest)
            results['txt'] = f"/download/{task_id}/txt"
        
        if md_file and md_file.exists():
            dest = Path(output_dir) / md_file.name
            shutil.copy2(md_file, dest)
            results['md'] = f"/download/{task_id}/md"
        
        if summary_file and summary_file.exists():
            dest = Path(output_dir) / summary_file.name
            shutil.copy2(summary_file, dest)
            results['summary'] = f"/download/{task_id}/summary"
        
        if json_file and json_file.exists():
            dest = Path(output_dir) / json_file.name
            shutil.copy2(json_file, dest)
            results['json'] = f"/download/{task_id}/json"
        
        # Читаем содержимое для отображения
        text_content = ""
        summary_content = ""
        
        # Отладочная информация
        print(f"DEBUG: Найденные файлы:")
        print(f"  txt_file: {txt_file}")
        print(f"  md_file: {md_file}")
        print(f"  summary_file: {summary_file}")
        print(f"  json_file: {json_file}")
        
        # Пробуем прочитать TXT файл
        if txt_file and txt_file.exists():
            try:
                with open(txt_file, 'r', encoding='utf-8') as f:
                    text_content = f.read()
                print(f"DEBUG: Прочитан TXT файл, длина: {len(text_content)} символов")
            except Exception as e:
                print(f"DEBUG: Ошибка при чтении TXT: {e}")
        
        # Если TXT не найден или пустой, пробуем прочитать MD
        if not text_content and md_file and md_file.exists():
            try:
                with open(md_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # Убираем markdown заголовки для отображения
                    lines = content.split('\n')
                    text_lines = []
                    for line in lines:
                        if not line.startswith('#'):
                            text_lines.append(line)
                    text_content = '\n'.join(text_lines).strip()
                print(f"DEBUG: Прочитан MD файл, длина: {len(text_content)} символов")
            except Exception as e:
                print(f"DEBUG: Ошибка при чтении MD: {e}")
        
        # Если все еще пусто, показываем сообщение
        if not text_content:
            text_content = "Текст не найден. Файлы могли быть созданы, но не найдены.\nПопробуйте скачать файлы через кнопки ниже."
            print(f"DEBUG: Текст не найден! Проверяем файлы в {base_dir}")
            # Выводим список всех файлов для отладки
            for f in base_dir.glob("*"):
                if f.is_file():
                    print(f"  Найден файл: {f.name}")
        
        # Читаем summary
        if summary_file and summary_file.exists():
            try:
                with open(summary_file, 'r', encoding='utf-8') as f:
                    summary_content = f.read()
            except Exception as e:
                print(f"DEBUG: Ошибка при чтении summary: {e}")
        elif do_summary:
            summary_content = "Саммари не было сгенерировано.\n\nДля использования саммари:\n1. Установите Ollama: https://ollama.ai\n2. Запустите: ollama serve\n3. Загрузите модель: ollama run gemma2:27b\n\nИли отключите генерацию саммари в настройках."
        
        return jsonify({
            'success': True,
            'task_id': task_id,
            'text': text_content,
            'summary': summary_content,
            'downloads': results
        })
    
    except Exception as e:
        import traceback
        error_msg = str(e)
        traceback.print_exc()
        return jsonify({
            'error': f'Ошибка при обработке: {error_msg}',
            'traceback': traceback.format_exc()
        }), 500


@app.route('/download/<task_id>/<file_type>')
def download_file(task_id, file_type):
    """Скачивание результата обработки."""
    output_dir = Path(app.config['OUTPUT_FOLDER']) / task_id
    
    file_map = {
        'txt': '*.txt',
        'md': '*.md',
        'summary': '*_summary.md',
        'json': '*_tagged.json'
    }
    
    if file_type not in file_map:
        return jsonify({'error': 'Неверный тип файла'}), 400
    
    # Ищем файл
    pattern = file_map[file_type]
    files = list(output_dir.glob(pattern))
    
    if not files:
        return jsonify({'error': 'Файл не найден'}), 404
    
    file_path = files[0]
    return send_file(
        str(file_path),
        as_attachment=True,
        download_name=file_path.name
    )


@app.route('/health')
def health():
    """Проверка здоровья сервера."""
    return jsonify({'status': 'ok'})


if __name__ == '__main__':
    # Запуск сервера
    app.run(host='0.0.0.0', port=5000, debug=False)

