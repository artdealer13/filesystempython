#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Синхронизатор папок - синхронизирует содержимое двух папок
"""

import os
import shutil
import argparse
from pathlib import Path


def sync_folders(source_dir, dest_dir, dry_run=False):
    """
    Синхронизирует содержимое source_dir в dest_dir
    
    Args:
        source_dir: исходная директория (источник)
        dest_dir: целевая директория (назначение)
        dry_run: если True, только показывает что будет сделано
        
    Returns:
        tuple: (скопировано, обновлено)
    """
    copied_count = 0
    updated_count = 0
    
    # Обрабатываем все файлы в исходной директории
    for root, dirs, files in os.walk(source_dir):
        # Получаем относительный путь от исходной директории
        rel_path = os.path.relpath(root, source_dir)
        
        # Создаём соответствующую структуру в целевой директории
        if rel_path == '.':
            dest_root = dest_dir
        else:
            dest_root = os.path.join(dest_dir, rel_path)
        
        # Создаём папки если их нет
        if not dry_run:
            try:
                os.makedirs(dest_root, exist_ok=True)
            except (OSError, PermissionError) as e:
                print(f"Ошибка при создании папки {dest_root}: {str(e)}")
                continue
        
        # Обрабатываем файлы
        for file in files:
            source_file = os.path.join(root, file)
            dest_file = os.path.join(dest_root, file)
            
            try:
                # Проверяем существование файла в назначении
                if not os.path.exists(dest_file):
                    # Файл отсутствует - копируем
                    if dry_run:
                        print(f"  [КОПИРОВАТЬ] {os.path.relpath(source_file, source_dir)} -> {os.path.relpath(dest_file, dest_dir)}")
                    else:
                        shutil.copy2(source_file, dest_file)
                    copied_count += 1
                else:
                    # Файл существует - проверяем время модификации
                    source_mtime = os.path.getmtime(source_file)
                    dest_mtime = os.path.getmtime(dest_file)
                    
                    if source_mtime > dest_mtime:
                        # Файл в источнике новее - обновляем
                        if dry_run:
                            print(f"  [ОБНОВИТЬ] {os.path.relpath(source_file, source_dir)} -> {os.path.relpath(dest_file, dest_dir)}")
                        else:
                            shutil.copy2(source_file, dest_file)
                        updated_count += 1
                    # Если файл в назначении новее или одинаковый, ничего не делаем
                    
            except (OSError, PermissionError, shutil.Error) as e:
                print(f"Ошибка при обработке {source_file}: {str(e)}")
                continue
    
    return copied_count, updated_count


def main():
    """Главная функция программы"""
    parser = argparse.ArgumentParser(
        description='Синхронизация содержимого двух папок',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python folder_sync.py /path/to/source /path/to/dest
  python folder_sync.py /path/to/source /path/to/dest --dry-run
        """
    )
    parser.add_argument(
        'source',
        help='Исходная директория (источник)'
    )
    parser.add_argument(
        'dest',
        help='Целевая директория (назначение)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Показать что будет сделано без реальной синхронизации'
    )
    
    args = parser.parse_args()
    
    source_dir = os.path.abspath(os.path.expanduser(args.source))
    dest_dir = os.path.abspath(os.path.expanduser(args.dest))
    
    # Проверяем исходную директорию
    if not os.path.exists(source_dir):
        print(f"Ошибка: исходная директория '{source_dir}' не существует!")
        return
    
    if not os.path.isdir(source_dir):
        print(f"Ошибка: '{source_dir}' не является директорией!")
        return
    
    # Проверяем целевую директорию (создаём если её нет)
    if not os.path.exists(dest_dir):
        if not args.dry_run:
            try:
                os.makedirs(dest_dir, exist_ok=True)
                print(f"Создана целевая директория: {dest_dir}")
            except (OSError, PermissionError) as e:
                print(f"Ошибка при создании целевой директории: {str(e)}")
                return
        else:
            print(f"Целевая директория будет создана: {dest_dir}")
    elif not os.path.isdir(dest_dir):
        print(f"Ошибка: '{dest_dir}' не является директорией!")
        return
    
    # Проверяем что директории не одинаковые
    if os.path.abspath(source_dir) == os.path.abspath(dest_dir):
        print("Ошибка: исходная и целевая директории не могут быть одинаковыми!")
        return
    
    print("=" * 70)
    print("СИНХРОНИЗАЦИЯ ПАПОК")
    print("=" * 70)
    
    if args.dry_run:
        print("\n=== РЕЖИМ ПРЕДПРОСМОТРА (--dry-run) ===\n")
    
    print(f"Источник: {source_dir}")
    print(f"Назначение: {dest_dir}")
    
    if args.dry_run:
        print("\nБудут выполнены следующие действия:\n")
    else:
        print("\nСинхронизация...\n")
    
    # Синхронизируем
    copied, updated = sync_folders(source_dir, dest_dir, dry_run=args.dry_run)
    
    print("\n" + "-" * 70)
    print(f"Результаты:")
    print(f"  Скопировано новых файлов: {copied}")
    print(f"  Обновлено файлов: {updated}")
    print("=" * 70)


if __name__ == "__main__":
    main()

