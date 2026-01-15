#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Очистка мусора - удаляет временные файлы и пустые папки
"""

import os
import argparse
from pathlib import Path


def format_size(size_bytes):
    """Форматирует размер файла в читаемый вид"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} GB"


def is_temp_file(filename):
    """
    Проверяет, является ли файл временным
    
    Args:
        filename: имя файла
        
    Returns:
        bool: True если файл временный
    """
    temp_extensions = {'.tmp', '.bak'}
    temp_prefixes = {'~', '.~'}
    temp_suffixes = {'~'}
    
    name_lower = filename.lower()
    
    # Проверка расширения
    _, ext = os.path.splitext(name_lower)
    if ext in temp_extensions:
        return True
    
    # Проверка префикса
    if any(filename.startswith(prefix) for prefix in temp_prefixes):
        return True
    
    # Проверка суффикса
    if filename.endswith('~'):
        return True
    
    return False


def find_items_to_delete(directory_path, min_size_kb=1):
    """
    Находит файлы и папки для удаления
    
    Args:
        directory_path: путь к директории
        min_size_kb: минимальный размер файла в KB (меньше будут удалены)
        
    Returns:
        tuple: (files_to_delete, empty_dirs)
    """
    files_to_delete = []
    empty_dirs = []
    min_size_bytes = min_size_kb * 1024
    
    # Находим все пустые папки (сначала в глубину, потом обрабатываем)
    for root, dirs, files in os.walk(directory_path, topdown=False):
        # Проверяем пустые папки
        try:
            if not os.listdir(root):
                empty_dirs.append(root)
        except (OSError, PermissionError):
            continue
        
        # Проверяем файлы
        for file in files:
            file_path = os.path.join(root, file)
            try:
                if is_temp_file(file):
                    files_to_delete.append(file_path)
                elif min_size_kb > 0:
                    file_size = os.path.getsize(file_path)
                    if file_size < min_size_bytes:
                        files_to_delete.append((file_path, file_size))
                    else:
                        files_to_delete.append(file_path)
            except (OSError, PermissionError):
                continue
    
    return files_to_delete, empty_dirs


def delete_files_and_dirs(items_to_delete, empty_dirs, dry_run=False):
    """
    Удаляет файлы и папки
    
    Args:
        items_to_delete: список файлов для удаления
        empty_dirs: список пустых директорий
        dry_run: если True, только показывает что будет удалено
    """
    deleted_files = 0
    deleted_dirs = 0
    total_size = 0
    
    if dry_run:
        print("\n=== РЕЖИМ ПРЕДПРОСМОТРА (--dry-run) ===\n")
        print("Файлы для удаления:")
        print("-" * 70)
    else:
        print("\n=== УДАЛЕНИЕ ===\n")
    
    # Удаляем файлы
    for item in items_to_delete:
        if isinstance(item, tuple):
            file_path, file_size = item
            size_str = f" ({format_size(file_size)})"
        else:
            file_path = item
            try:
                file_size = os.path.getsize(file_path)
                size_str = f" ({format_size(file_size)})"
                total_size += file_size
            except (OSError, PermissionError):
                size_str = ""
        
        try:
            if dry_run:
                print(f"  [ФАЙЛ] {file_path}{size_str}")
            else:
                os.remove(file_path)
                deleted_files += 1
        except (OSError, PermissionError) as e:
            if not dry_run:
                print(f"Ошибка при удалении {file_path}: {str(e)}")
    
    # Удаляем пустые папки
    if empty_dirs:
        if dry_run:
            print("\nПустые папки для удаления:")
            print("-" * 70)
        
        for dir_path in empty_dirs:
            try:
                if dry_run:
                    print(f"  [ПАПКА] {dir_path}")
                else:
                    os.rmdir(dir_path)
                    deleted_dirs += 1
            except (OSError, PermissionError) as e:
                if not dry_run:
                    print(f"Ошибка при удалении папки {dir_path}: {str(e)}")
    
    if dry_run:
        print(f"\nВсего будет удалено:")
        print(f"  Файлов: {len(items_to_delete)}")
        print(f"  Пустых папок: {len(empty_dirs)}")
        if total_size > 0:
            print(f"  Освободится места: {format_size(total_size)}")
    else:
        print(f"\nУспешно удалено:")
        print(f"  Файлов: {deleted_files}")
        print(f"  Пустых папок: {deleted_dirs}")


def main():
    """Главная функция программы"""
    parser = argparse.ArgumentParser(
        description='Очистка мусорных файлов и пустых папок',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        'directory',
        nargs='?',
        default=os.getcwd(),
        help='Путь к директории для очистки (по умолчанию: текущая директория)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Показать что будет удалено без реального удаления'
    )
    parser.add_argument(
        '--min-size',
        type=int,
        default=1,
        help='Минимальный размер файла в KB (меньше будут удалены, 0 = отключить)'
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
    print("ОЧИСТКА МУСОРА")
    print("=" * 70)
    print(f"\nДиректория: {directory_path}")
    print(f"Минимальный размер файла для удаления: {args.min_size} KB")
    
    # Находим файлы и папки для удаления
    files_to_delete, empty_dirs = find_items_to_delete(directory_path, args.min_size)
    
    if not files_to_delete and not empty_dirs:
        print("\nМусорных файлов и пустых папок не найдено!")
        return
    
    # Удаляем (или показываем что будет удалено)
    delete_files_and_dirs(files_to_delete, empty_dirs, dry_run=args.dry_run)
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()

