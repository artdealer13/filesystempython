#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Поиск дубликатов - находит дублирующиеся файлы по хешу
"""

import os
import hashlib
from collections import defaultdict
import argparse


def calculate_file_hash(file_path, chunk_size=8192):
    """
    Вычисляет MD5 хеш файла
    
    Args:
        file_path: путь к файлу
        chunk_size: размер блока для чтения
        
    Returns:
        str: MD5 хеш файла или None при ошибке
    """
    md5_hash = hashlib.md5()
    try:
        with open(file_path, 'rb') as f:
            while chunk := f.read(chunk_size):
                md5_hash.update(chunk)
        return md5_hash.hexdigest()
    except (OSError, PermissionError):
        return None


def format_size(size_bytes):
    """Форматирует размер файла в читаемый вид"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} GB"


def find_duplicates(directory_path):
    """
    Находит дубликаты файлов в директории
    
    Args:
        directory_path: путь к директории
        
    Returns:
        dict: словарь {хеш: [список путей к файлам]}
    """
    # Директории для игнорирования
    ignore_dirs = {'.git', '.venv', 'venv', 'env', '__pycache__', '.idea', '.vscode', 'node_modules', '.pytest_cache', 'backups'}
    
    # Сначала группируем по размеру (эффективнее)
    files_by_size = defaultdict(list)
    
    print("Шаг 1: Группировка файлов по размеру...")
    for root, dirs, files in os.walk(directory_path):
        # Фильтруем директории для игнорирования
        dirs[:] = [d for d in dirs if d not in ignore_dirs and not d.startswith('.')]
        
        for file in files:
            # Пропускаем скрытые файлы и служебные
            if file.startswith('.') or file.endswith(('.pyc', '.pyo', '.pyd')):
                continue
                
            file_path = os.path.join(root, file)
            try:
                file_size = os.path.getsize(file_path)
                files_by_size[file_size].append(file_path)
            except (OSError, PermissionError):
                continue
    
    # Оставляем только группы с более чем одним файлом
    candidate_groups = {size: paths for size, paths in files_by_size.items() if len(paths) > 1}
    
    print(f"Найдено {len(candidate_groups)} групп файлов одинакового размера")
    
    # Теперь вычисляем хеши только для кандидатов
    print("Шаг 2: Вычисление хешей для кандидатов...")
    files_by_hash = defaultdict(list)
    
    total_candidates = sum(len(paths) for paths in candidate_groups.values())
    processed = 0
    
    for size, paths in candidate_groups.items():
        for file_path in paths:
            processed += 1
            if processed % 100 == 0:
                print(f"  Обработано: {processed}/{total_candidates}", end='\r')
            
            file_hash = calculate_file_hash(file_path)
            if file_hash:
                files_by_hash[file_hash].append(file_path)
    
    print(f"  Обработано: {processed}/{total_candidates}")
    
    # Оставляем только дубликаты (более одного файла с одинаковым хешем)
    duplicates = {hash_val: paths for hash_val, paths in files_by_hash.items() if len(paths) > 1}
    
    return duplicates


def print_duplicates(duplicates):
    """
    Выводит информацию о найденных дубликатах
    
    Args:
        duplicates: словарь {хеш: [список путей]}
    """
    if not duplicates:
        print("\nДубликаты не найдены!")
        return
    
    print("\n" + "=" * 70)
    print(f"НАЙДЕНО ДУБЛИКАТОВ: {len(duplicates)} групп")
    print("=" * 70)
    
    total_duplicate_files = 0
    total_wasted_space = 0
    
    for i, (file_hash, file_paths) in enumerate(duplicates.items(), 1):
        # Получаем размер одного файла (все одинаковые)
        try:
            file_size = os.path.getsize(file_paths[0])
            wasted_space = file_size * (len(file_paths) - 1)
            total_wasted_space += wasted_space
        except (OSError, PermissionError):
            file_size = 0
            wasted_space = 0
        
        print(f"\nГруппа {i} (хеш: {file_hash[:16]}...):")
        print(f"  Размер файла: {format_size(file_size)}")
        print(f"  Количество дубликатов: {len(file_paths)}")
        print(f"  Можно освободить: {format_size(wasted_space)}")
        print("  Файлы:")
        
        for file_path in file_paths:
            print(f"    - {file_path}")
        
        total_duplicate_files += len(file_paths)
    
    print("\n" + "-" * 70)
    print(f"Итого:")
    print(f"  Групп дубликатов: {len(duplicates)}")
    print(f"  Всего дублирующихся файлов: {total_duplicate_files}")
    print(f"  Можно освободить места: {format_size(total_wasted_space)}")
    print("=" * 70)


def main():
    """Главная функция программы"""
    parser = argparse.ArgumentParser(
        description='Поиск дублирующихся файлов в директории',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        'directory',
        nargs='?',
        default=os.getcwd(),
        help='Путь к директории для поиска (по умолчанию: текущая директория)'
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
    print("ПОИСК ДУБЛИКАТОВ")
    print("=" * 70)
    print(f"\nДиректория: {directory_path}")
    
    # Находим дубликаты
    duplicates = find_duplicates(directory_path)
    
    # Выводим результаты
    print_duplicates(duplicates)


if __name__ == "__main__":
    main()

