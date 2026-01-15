#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Резервное копирование - создаёт ZIP-архив указанной папки
"""

import os
import shutil
import argparse
from datetime import datetime


def create_backup(source_directory, backup_dir='backups'):
    """
    Создаёт ZIP-архив указанной папки
    
    Args:
        source_directory: путь к папке для резервного копирования
        backup_dir: имя папки для сохранения архивов (относительно скрипта)
        
    Returns:
        str: путь к созданному архиву или None при ошибке
    """
    # Получаем директорию скрипта
    script_dir = os.path.dirname(os.path.abspath(__file__))
    backups_path = os.path.join(script_dir, backup_dir)
    
    # Создаём папку backups если её нет
    try:
        os.makedirs(backups_path, exist_ok=True)
    except (OSError, PermissionError) as e:
        print(f"Ошибка при создании папки {backups_path}: {str(e)}")
        return None
    
    # Формируем имя архива с текущей датой
    date_str = datetime.now().strftime('%Y-%m-%d')
    source_name = os.path.basename(os.path.abspath(source_directory))
    if not source_name:
        source_name = "backup"
    
    archive_name = f"{source_name}_backup_{date_str}.zip"
    archive_path = os.path.join(backups_path, archive_name)
    
    # Если архив с таким именем уже существует, добавляем время
    if os.path.exists(archive_path):
        time_str = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        archive_name = f"{source_name}_backup_{time_str}.zip"
        archive_path = os.path.join(backups_path, archive_name)
    
    try:
        print(f"Создание архива: {archive_name}")
        print(f"Источник: {source_directory}")
        print(f"Назначение: {archive_path}")
        print("Пожалуйста, подождите...")
        
        # Создаём архив
        shutil.make_archive(
            base_name=os.path.splitext(archive_path)[0],
            format='zip',
            root_dir=os.path.dirname(source_directory),
            base_dir=os.path.basename(source_directory)
        )
        
        # Проверяем размер архива
        archive_size = os.path.getsize(archive_path)
        size_mb = archive_size / (1024 * 1024)
        
        print(f"\nРезервная копия успешно создана!")
        print(f"  Размер архива: {size_mb:.2f} MB")
        print(f"  Путь: {archive_path}")
        
        return archive_path
        
    except (OSError, PermissionError, shutil.Error) as e:
        print(f"\nОшибка при создании архива: {str(e)}")
        return None


def main():
    """Главная функция программы"""
    parser = argparse.ArgumentParser(
        description='Создание резервной копии папки в ZIP-архив',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        'directory',
        nargs='?',
        help='Путь к папке для резервного копирования'
    )
    parser.add_argument(
        '--backup-dir',
        default='backups',
        help='Имя папки для сохранения архивов (по умолчанию: backups)'
    )
    
    args = parser.parse_args()
    
    # Если директория не указана, запрашиваем
    if not args.directory:
        source_directory = input("Введите путь к папке для резервного копирования: ").strip()
        source_directory = source_directory.strip('"').strip("'")
    else:
        source_directory = args.directory
    
    if not source_directory:
        source_directory = os.getcwd()
        print(f"Используется текущая директория: {source_directory}")
    
    source_directory = os.path.abspath(os.path.expanduser(source_directory))
    
    # Проверяем существование директории
    if not os.path.exists(source_directory):
        print(f"Ошибка: директория '{source_directory}' не существует!")
        return
    
    if not os.path.isdir(source_directory):
        print(f"Ошибка: '{source_directory}' не является директорией!")
        return
    
    print("=" * 70)
    print("СОЗДАНИЕ РЕЗЕРВНОЙ КОПИИ")
    print("=" * 70)
    
    # Создаём резервную копию
    archive_path = create_backup(source_directory, args.backup_dir)
    
    if archive_path:
        print("\n" + "=" * 70)


if __name__ == "__main__":
    main()

