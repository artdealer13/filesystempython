#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Восстановление структуры - создает структуру папок и файлов из списка путей
"""

import os
import argparse
from pathlib import Path


def restore_structure(structure_file, base_dir=None, dry_run=False):
    """
    Восстанавливает структуру из файла со списком путей
    
    Args:
        structure_file: путь к файлу со списком путей
        base_dir: базовая директория для создания структуры (если None - текущая)
        dry_run: если True, только показывает что будет создано
        
    Returns:
        tuple: (создано папок, создано файлов, ошибки)
    """
    if base_dir is None:
        base_dir = os.getcwd()
    
    base_dir = os.path.abspath(os.path.expanduser(base_dir))
    
    # Читаем список путей из файла
    try:
        with open(structure_file, 'r', encoding='utf-8') as f:
            paths = [line.strip() for line in f if line.strip() and not line.strip().startswith('#')]
    except Exception as e:
        print(f"Ошибка при чтении файла структуры: {str(e)}")
        return 0, 0, 1
    
    created_dirs = set()
    created_files = 0
    errors = 0
    
    if dry_run:
        print("\n=== РЕЖИМ ПРЕДПРОСМОТРА (--dry-run) ===\n")
        print("Будут созданы следующие элементы:\n")
    
    for path in paths:
        # Нормализуем путь (убираем ведущие слэши и точки)
        path = path.lstrip('/').lstrip('\\').lstrip('.')
        
        if not path:
            continue
        
        # Полный путь к элементу
        full_path = os.path.join(base_dir, path)
        
        # Определяем что это - файл или папка
        # Если путь заканчивается на / или \ - это папка
        # Иначе - считаем файлом если есть расширение или если это не просто имя
        if path.endswith('/') or path.endswith('\\'):
            # Это папка
            dir_path = full_path.rstrip('/').rstrip('\\')
            
            if not dry_run:
                try:
                    os.makedirs(dir_path, exist_ok=True)
                    if dir_path not in created_dirs:
                        created_dirs.add(dir_path)
                        print(f"  [ПАПКА] {path}")
                except Exception as e:
                    print(f"  [ОШИБКА] {path}: {str(e)}")
                    errors += 1
            else:
                print(f"  [ПАПКА] {path}")
        else:
            # Это файл - нужно создать папку и файл
            file_dir = os.path.dirname(full_path)
            
            if not dry_run:
                try:
                    # Создаем папки если нужно
                    if file_dir and file_dir not in created_dirs:
                        os.makedirs(file_dir, exist_ok=True)
                        created_dirs.add(file_dir)
                    
                    # Создаем пустой файл
                    if not os.path.exists(full_path):
                        with open(full_path, 'w', encoding='utf-8') as f:
                            pass  # Создаем пустой файл
                        created_files += 1
                        print(f"  [ФАЙЛ] {path}")
                    
                except Exception as e:
                    print(f"  [ОШИБКА] {path}: {str(e)}")
                    errors += 1
            else:
                print(f"  [ФАЙЛ] {path}")
    
    # Подсчитываем уникальные папки (включая созданные для файлов)
    if not dry_run:
        dirs_count = len(created_dirs)
    else:
        # В dry-run просто считаем уникальные директории из путей
        dirs_set = set()
        for path in paths:
            if path.endswith('/') or path.endswith('\\'):
                dirs_set.add(path.rstrip('/').rstrip('\\'))
            else:
                dir_part = os.path.dirname(path)
                if dir_part:
                    dirs_set.add(dir_part)
        dirs_count = len(dirs_set)
    
    return dirs_count, created_files, errors


def main():
    """Главная функция программы"""
    parser = argparse.ArgumentParser(
        description='Восстанавливает структуру папок и файлов из списка путей',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Формат файла structure.txt:
Каждая строка - это путь к файлу или папке.
Папки должны заканчиваться на / или \\
Пустые строки и строки начинающиеся с # игнорируются.

Пример:
project/src/main.py
project/docs/
project/tests/test1.py
        """
    )
    parser.add_argument(
        'structure_file',
        help='Путь к файлу со списком путей (structure.txt)'
    )
    parser.add_argument(
        '--base-dir',
        default=None,
        help='Базовая директория для создания структуры (по умолчанию: текущая)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Показать что будет создано без реального создания'
    )
    
    args = parser.parse_args()
    
    structure_file = os.path.abspath(os.path.expanduser(args.structure_file))
    
    # Проверяем существование файла структуры
    if not os.path.exists(structure_file):
        print(f"Ошибка: файл '{structure_file}' не существует!")
        return
    
    if not os.path.isfile(structure_file):
        print(f"Ошибка: '{structure_file}' не является файлом!")
        return
    
    base_dir = args.base_dir
    if base_dir:
        base_dir = os.path.abspath(os.path.expanduser(base_dir))
        if not os.path.exists(base_dir):
            try:
                os.makedirs(base_dir, exist_ok=True)
            except Exception as e:
                print(f"Ошибка при создании базовой директории: {str(e)}")
                return
    
    print("=" * 70)
    print("ВОССТАНОВЛЕНИЕ СТРУКТУРЫ")
    print("=" * 70)
    print(f"\nФайл структуры: {structure_file}")
    print(f"Базовая директория: {base_dir or os.getcwd()}")
    
    # Восстанавливаем структуру
    dirs, files, errors = restore_structure(structure_file, base_dir, dry_run=args.dry_run)
    
    print("\n" + "-" * 70)
    print(f"Результаты:")
    print(f"  Создано папок: {dirs}")
    print(f"  Создано файлов: {files}")
    if errors > 0:
        print(f"  Ошибок: {errors}")
    print("=" * 70)


if __name__ == "__main__":
    main()

