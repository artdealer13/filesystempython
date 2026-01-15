#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Каталогизатор медиа - сортирует фото и видео по дате создания
"""

import os
import shutil
import argparse
from datetime import datetime
import stat


def get_file_creation_date(file_path):
    """
    Получает дату создания файла
    
    Args:
        file_path: путь к файлу
        
    Returns:
        datetime: дата создания или None при ошибке
    """
    try:
        # Пробуем получить время создания (birthtime) - работает на macOS/Linux
        file_stat = os.stat(file_path)
        
        # На macOS есть st_birthtime
        if hasattr(file_stat, 'st_birthtime'):
            timestamp = file_stat.st_birthtime
        else:
            # На Linux может не быть birthtime, используем st_mtime
            # или st_ctime (время изменения метаданных)
            timestamp = file_stat.st_ctime
        
        return datetime.fromtimestamp(timestamp)
    except (OSError, PermissionError):
        # Если не удалось получить дату создания, используем дату модификации
        try:
            mtime = os.path.getmtime(file_path)
            return datetime.fromtimestamp(mtime)
        except (OSError, PermissionError):
            return None


def organize_media_files(directory_path, dry_run=False):
    """
    Организует медиа-файлы по папкам по дате создания
    
    Args:
        directory_path: путь к директории с медиа-файлами
        dry_run: если True, только показывает что будет сделано
        
    Returns:
        dict: статистика по перемещённым файлам
    """
    # Определения медиа-файлов
    photo_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.tiff', '.tif'}
    video_extensions = {'.mp4', '.mov', '.avi', '.mkv', '.wmv', '.flv', '.webm', '.m4v'}
    
    stats = {
        'photos': 0,
        'videos': 0,
        'errors': 0
    }
    
    # Создаём папки для фото и видео
    photos_dir = os.path.join(directory_path, 'photos')
    videos_dir = os.path.join(directory_path, 'videos')
    
    if not dry_run:
        os.makedirs(photos_dir, exist_ok=True)
        os.makedirs(videos_dir, exist_ok=True)
    
    # Обрабатываем файлы в директории (только файлы в корне, не рекурсивно)
    try:
        files = [f for f in os.listdir(directory_path) 
                 if os.path.isfile(os.path.join(directory_path, f))]
    except (OSError, PermissionError) as e:
        print(f"Ошибка при чтении директории: {str(e)}")
        return stats
    
    for filename in files:
        file_path = os.path.join(directory_path, filename)
        
        # Получаем расширение файла
        _, ext = os.path.splitext(filename.lower())
        
        # Определяем тип файла и целевую папку
        target_base_dir = None
        file_type = None
        
        if ext in photo_extensions:
            target_base_dir = photos_dir
            file_type = 'photo'
        elif ext in video_extensions:
            target_base_dir = videos_dir
            file_type = 'video'
        else:
            continue  # Пропускаем файлы не медиа-типа
        
        # Получаем дату создания файла
        creation_date = get_file_creation_date(file_path)
        if not creation_date:
            print(f"Предупреждение: не удалось получить дату для {filename}, используется текущая дата")
            creation_date = datetime.now()
        
        # Формируем путь к папке YYYY-MM
        year_month = creation_date.strftime('%Y-%m')
        target_dir = os.path.join(target_base_dir, year_month)
        
        if not dry_run:
            os.makedirs(target_dir, exist_ok=True)
        
        # Формируем путь к целевому файлу
        target_file_path = os.path.join(target_dir, filename)
        
        # Проверяем на дубликаты
        if os.path.exists(target_file_path):
            # Добавляем номер к имени файла
            base, ext_full = os.path.splitext(filename)
            counter = 1
            while os.path.exists(target_file_path):
                new_filename = f"{base}_{counter}{ext_full}"
                target_file_path = os.path.join(target_dir, new_filename)
                counter += 1
        
        try:
            if dry_run:
                print(f"  [ПЕРЕМЕСТИТЬ] {filename} -> {os.path.relpath(target_file_path, directory_path)}")
            else:
                shutil.move(file_path, target_file_path)
            
            if file_type == 'photo':
                stats['photos'] += 1
            elif file_type == 'video':
                stats['videos'] += 1
                
        except (OSError, PermissionError, shutil.Error) as e:
            print(f"Ошибка при перемещении {filename}: {str(e)}")
            stats['errors'] += 1
    
    return stats


def main():
    """Главная функция программы"""
    parser = argparse.ArgumentParser(
        description='Организует фото и видео файлы по папкам по дате создания',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Файлы будут организованы следующим образом:
  photos/YYYY-MM/ - для фотографий (.jpg, .png и т.д.)
  videos/YYYY-MM/ - для видео (.mp4, .mov и т.д.)
Где YYYY-MM - год и месяц создания файла.
        """
    )
    parser.add_argument(
        'directory',
        nargs='?',
        default=os.getcwd(),
        help='Путь к директории с медиа-файлами (по умолчанию: текущая директория)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Показать что будет сделано без реального перемещения'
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
    
    print("=" * 70)
    print("КАТАЛОГИЗАТОР МЕДИА")
    print("=" * 70)
    
    if args.dry_run:
        print("\n=== РЕЖИМ ПРЕДПРОСМОТРА (--dry-run) ===\n")
    
    print(f"Директория: {directory_path}")
    print("\nОрганизация файлов...\n")
    
    # Организуем медиа-файлы
    stats = organize_media_files(directory_path, dry_run=args.dry_run)
    
    print("\n" + "-" * 70)
    print(f"Результаты:")
    print(f"  Перемещено фотографий: {stats['photos']}")
    print(f"  Перемещено видео: {stats['videos']}")
    if stats['errors'] > 0:
        print(f"  Ошибок: {stats['errors']}")
    print("=" * 70)


if __name__ == "__main__":
    main()

