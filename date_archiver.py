#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Архиватор по дате - архивирует файлы измененные в указанный день
"""

import os
import shutil
import argparse
from datetime import datetime, date, timedelta


def parse_date(date_string):
    """
    Парсит дату из строки
    
    Args:
        date_string: строка с датой (форматы: YYYY-MM-DD, today, yesterday, N days ago)
        
    Returns:
        date: объект даты или None при ошибке
    """
    date_string = date_string.strip().lower()
    
    # Специальные значения
    if date_string == 'today':
        return date.today()
    elif date_string == 'yesterday':
        return date.today() - timedelta(days=1)
    elif date_string.endswith(' days ago'):
        try:
            days = int(date_string.replace(' days ago', '').strip())
            return date.today() - timedelta(days=days)
        except ValueError:
            pass
    
    # Парсим формат YYYY-MM-DD
    try:
        return datetime.strptime(date_string, '%Y-%m-%d').date()
    except ValueError:
        pass
    
    # Пробуем другие форматы
    formats = ['%d.%m.%Y', '%m/%d/%Y', '%Y/%m/%d']
    for fmt in formats:
        try:
            return datetime.strptime(date_string, fmt).date()
        except ValueError:
            continue
    
    return None


def files_modified_on_date(directory_path, target_date):
    """
    Находит все файлы измененные в указанную дату
    
    Args:
        directory_path: путь к директории
        target_date: дата для поиска
        
    Returns:
        list: список путей к файлам
    """
    matching_files = []
    
    for root, dirs, files in os.walk(directory_path):
        for file in files:
            file_path = os.path.join(root, file)
            try:
                # Получаем время модификации
                mtime = os.path.getmtime(file_path)
                file_date = datetime.fromtimestamp(mtime).date()
                
                # Сравниваем даты
                if file_date == target_date:
                    matching_files.append(file_path)
                    
            except (OSError, PermissionError):
                continue
    
    return matching_files


def create_date_archive(directory_path, target_date, archive_name=None, output_dir=None):
    """
    Создает архив файлов измененных в указанную дату
    
    Args:
        directory_path: путь к директории для поиска
        target_date: дата для фильтрации
        archive_name: имя архива (если None - генерируется автоматически)
        output_dir: директория для сохранения архива (если None - та же директория)
        
    Returns:
        str: путь к созданному архиву или None при ошибке
    """
    # Находим файлы
    files_to_archive = files_modified_on_date(directory_path, target_date)
    
    if not files_to_archive:
        print(f"Файлы измененные {target_date} не найдены!")
        return None
    
    # Определяем имя архива
    if archive_name is None:
        date_str = target_date.strftime('%Y-%m-%d')
        archive_name = f"archive_{date_str}.zip"
    
    # Определяем директорию для архива
    if output_dir is None:
        output_dir = directory_path
    else:
        output_dir = os.path.abspath(os.path.expanduser(output_dir))
        os.makedirs(output_dir, exist_ok=True)
    
    archive_path = os.path.join(output_dir, archive_name)
    
    # Если архив уже существует, добавляем номер
    base_archive_path = archive_path
    counter = 1
    while os.path.exists(archive_path):
        base, ext = os.path.splitext(base_archive_path)
        archive_path = f"{base}_{counter}{ext}"
        counter += 1
    
    print(f"\nНайдено файлов для архивирования: {len(files_to_archive)}")
    print(f"Создание архива: {archive_path}")
    print("Пожалуйста, подождите...\n")
    
    try:
        # Создаем временную директорию для организации файлов
        import tempfile
        temp_dir = tempfile.mkdtemp()
        
        try:
            # Копируем файлы в временную директорию, сохраняя структуру
            for file_path in files_to_archive:
                rel_path = os.path.relpath(file_path, directory_path)
                dest_path = os.path.join(temp_dir, rel_path)
                dest_dir = os.path.dirname(dest_path)
                
                os.makedirs(dest_dir, exist_ok=True)
                shutil.copy2(file_path, dest_path)
            
            # Создаем архив из временной директории
            shutil.make_archive(
                base_name=os.path.splitext(archive_path)[0],
                format='zip',
                root_dir=temp_dir
            )
            
            # Удаляем временную директорию
            shutil.rmtree(temp_dir)
            
            # Проверяем размер архива
            archive_size = os.path.getsize(archive_path)
            size_mb = archive_size / (1024 * 1024)
            
            print(f"Архив успешно создан!")
            print(f"  Файлов в архиве: {len(files_to_archive)}")
            print(f"  Размер архива: {size_mb:.2f} MB")
            print(f"  Путь: {archive_path}")
            
            return archive_path
            
        except Exception as e:
            # Удаляем временную директорию при ошибке
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            raise e
            
    except Exception as e:
        print(f"Ошибка при создании архива: {str(e)}")
        return None


def main():
    """Главная функция программы"""
    parser = argparse.ArgumentParser(
        description='Архивирует файлы измененные в указанный день',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python date_archiver.py --date 2026-01-15
  python date_archiver.py --date today
  python date_archiver.py --date "7 days ago" --output /path/to/backups
        """
    )
    parser.add_argument(
        'directory',
        nargs='?',
        default=os.getcwd(),
        help='Директория для поиска файлов (по умолчанию: текущая)'
    )
    parser.add_argument(
        '--date',
        required=True,
        help='Дата для поиска (форматы: YYYY-MM-DD, today, yesterday, "N days ago")'
    )
    parser.add_argument(
        '--output',
        default=None,
        help='Директория для сохранения архива (по умолчанию: та же директория)'
    )
    parser.add_argument(
        '--archive-name',
        default=None,
        help='Имя архива (по умолчанию: archive_YYYY-MM-DD.zip)'
    )
    
    args = parser.parse_args()
    
    directory_path = os.path.abspath(os.path.expanduser(args.directory))
    
    # Проверяем существование директории
    if not os.path.exists(directory_path):
        print(f"Ошибка: директория '{directory_path}' не существует!")
        return
    
    if not os.path.isdir(directory_path):
        print(f"Ошибка: '{directory_path}' не является директорией!")
        return
    
    # Парсим дату
    target_date = parse_date(args.date)
    if target_date is None:
        print(f"Ошибка: не удалось распарсить дату '{args.date}'")
        print("Поддерживаемые форматы: YYYY-MM-DD, today, yesterday, 'N days ago'")
        return
    
    print("=" * 70)
    print("АРХИВАТОР ПО ДАТЕ")
    print("=" * 70)
    print(f"\nДиректория: {directory_path}")
    print(f"Дата: {target_date} ({target_date.strftime('%d.%m.%Y')})")
    
    # Создаем архив
    archive_path = create_date_archive(
        directory_path,
        target_date,
        archive_name=args.archive_name,
        output_dir=args.output
    )
    
    if archive_path:
        print("\n" + "=" * 70)


if __name__ == "__main__":
    main()

