#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Лог-менеджер - архивирует и удаляет старые логи
"""

import os
import shutil
import argparse
from datetime import datetime, timedelta
from pathlib import Path


def get_file_age_days(file_path):
    """
    Возвращает возраст файла в днях на основе времени модификации
    
    Args:
        file_path: путь к файлу
        
    Returns:
        float: возраст файла в днях или None при ошибке
    """
    try:
        mtime = os.path.getmtime(file_path)
        file_time = datetime.fromtimestamp(mtime)
        age = datetime.now() - file_time
        return age.days
    except (OSError, PermissionError):
        return None


def format_size(size_bytes):
    """Форматирует размер файла в читаемый вид"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} GB"


def manage_logs(directory_path, archive_days=7, delete_days=30, archive_dir=None):
    """
    Управляет лог-файлами: архивирует и удаляет старые
    
    Args:
        directory_path: путь к директории с логами
        archive_days: архивировать логи старше N дней
        delete_days: удалять логи старше N дней
        archive_dir: путь к папке для архива (если None, создаётся logs/archive/)
        
    Returns:
        tuple: (архивировано, удалено, общий размер)
    """
    # Находим все .log файлы
    log_files = []
    for root, dirs, files in os.walk(directory_path):
        for file in files:
            if file.lower().endswith('.log'):
                log_path = os.path.join(root, file)
                log_files.append(log_path)
    
    if not log_files:
        print("Лог-файлы не найдены!")
        return 0, 0, 0
    
    # Определяем папку для архива
    if archive_dir is None:
        archive_dir = os.path.join(directory_path, 'logs', 'archive')
    else:
        archive_dir = os.path.abspath(os.path.expanduser(archive_dir))
    
    # Создаём папку для архива если её нет
    try:
        os.makedirs(archive_dir, exist_ok=True)
    except (OSError, PermissionError) as e:
        print(f"Ошибка при создании папки архива {archive_dir}: {str(e)}")
        return 0, 0, 0
    
    # Классифицируем файлы
    to_archive = []
    to_delete = []
    
    for log_path in log_files:
        age_days = get_file_age_days(log_path)
        if age_days is None:
            continue
        
        if age_days >= delete_days:
            to_delete.append(log_path)
        elif age_days >= archive_days:
            to_archive.append(log_path)
    
    archived_count = 0
    deleted_count = 0
    total_size = 0
    
    # Архивируем файлы
    if to_archive:
        print(f"\nАрхивирование логов старше {archive_days} дней...")
        for log_path in to_archive:
            try:
                # Создаём относительный путь для сохранения структуры
                rel_path = os.path.relpath(log_path, directory_path)
                archive_file_path = os.path.join(archive_dir, rel_path)
                archive_file_dir = os.path.dirname(archive_file_path)
                
                # Создаём подпапки если нужно
                os.makedirs(archive_file_dir, exist_ok=True)
                
                # Копируем файл
                shutil.copy2(log_path, archive_file_path)
                
                file_size = os.path.getsize(log_path)
                total_size += file_size
                archived_count += 1
                
                print(f"  [АРХИВ] {log_path}")
                
            except (OSError, PermissionError, shutil.Error) as e:
                print(f"  Ошибка при архивировании {log_path}: {str(e)}")
    
    # Удаляем старые файлы
    if to_delete:
        print(f"\nУдаление логов старше {delete_days} дней...")
        for log_path in to_delete:
            try:
                file_size = os.path.getsize(log_path)
                total_size += file_size
                os.remove(log_path)
                deleted_count += 1
                print(f"  [УДАЛЕНО] {log_path}")
                
            except (OSError, PermissionError) as e:
                print(f"  Ошибка при удалении {log_path}: {str(e)}")
    
    return archived_count, deleted_count, total_size


def main():
    """Главная функция программы"""
    parser = argparse.ArgumentParser(
        description='Управление лог-файлами: архивирование и удаление старых',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        'directory',
        nargs='?',
        default=os.getcwd(),
        help='Путь к директории с логами (по умолчанию: текущая директория)'
    )
    parser.add_argument(
        '--archive-days',
        type=int,
        default=7,
        help='Архивировать логи старше N дней (по умолчанию: 7)'
    )
    parser.add_argument(
        '--delete-days',
        type=int,
        default=30,
        help='Удалять логи старше N дней (по умолчанию: 30)'
    )
    parser.add_argument(
        '--archive-dir',
        default=None,
        help='Путь к папке для архива (по умолчанию: logs/archive/)'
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
    print("ЛОГ-МЕНЕДЖЕР")
    print("=" * 70)
    print(f"\nДиректория: {directory_path}")
    print(f"Архивирование логов старше: {args.archive_days} дней")
    print(f"Удаление логов старше: {args.delete_days} дней")
    
    # Управляем логами
    archived, deleted, total_size = manage_logs(
        directory_path,
        archive_days=args.archive_days,
        delete_days=args.delete_days,
        archive_dir=args.archive_dir
    )
    
    print("\n" + "-" * 70)
    print(f"Результаты:")
    print(f"  Архивировано файлов: {archived}")
    print(f"  Удалено файлов: {deleted}")
    if total_size > 0:
        print(f"  Обработано данных: {format_size(total_size)}")
    print("=" * 70)


if __name__ == "__main__":
    main()

