#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Файловый инспектор - анализирует директорию и выводит статистику
"""

import os
import argparse
from collections import defaultdict


# Директории и файлы, которые нужно игнорировать
IGNORE_DIRS = {'.git', '.venv', 'venv', 'env', '__pycache__', '.idea', '.vscode', 'node_modules', '.pytest_cache'}
IGNORE_PATTERNS = {'.pyc', '.pyo', '.pyd'}


def should_ignore(path, name):
    """
    Проверяет, нужно ли игнорировать файл или директорию
    
    Args:
        path: полный путь
        name: имя файла/директории
        
    Returns:
        bool: True если нужно игнорировать
    """
    # Игнорируем скрытые файлы и директории (начинающиеся с .)
    if name.startswith('.') and name not in ['.', '..']:
        # Но не игнорируем .txt и другие нормальные файлы
        if os.path.isfile(path) and '.' in name:
            return False
        return True
    
    # Игнорируем служебные директории
    if os.path.isdir(path) and name in IGNORE_DIRS:
        return True
    
    # Игнорируем файлы с определенными расширениями
    if os.path.isfile(path):
        _, ext = os.path.splitext(name)
        if ext in IGNORE_PATTERNS:
            return True
    
    return False


def format_size(size_bytes):
    """
    Форматирует размер файла в читаемый вид
    
    Args:
        size_bytes: размер в байтах
        
    Returns:
        str: отформатированный размер (B, KB, MB, GB)
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} PB"


def analyze_directory(directory_path):
    """
    Анализирует директорию и собирает статистику
    
    Args:
        directory_path: путь к директории для анализа
        
    Returns:
        tuple: (total_files, total_dirs, file_sizes, extensions_dict)
    """
    total_files = 0
    total_dirs = 0
    file_sizes = []  # список кортежей (путь, размер)
    extensions_dict = defaultdict(int)  # словарь для подсчета расширений
    
    try:
        for root, dirs, files in os.walk(directory_path):
            # Фильтруем директории для игнорирования
            dirs[:] = [d for d in dirs if not should_ignore(os.path.join(root, d), d)]
            
            # Подсчитываем директории
            total_dirs += len(dirs)
            
            # Обрабатываем файлы
            for file in files:
                file_path = os.path.join(root, file)
                
                # Пропускаем игнорируемые файлы
                if should_ignore(file_path, file):
                    continue
                
                total_files += 1
                
                try:
                    # Получаем размер файла
                    file_size = os.path.getsize(file_path)
                    file_sizes.append((file_path, file_size))
                    
                    # Получаем расширение файла
                    _, ext = os.path.splitext(file)
                    # Если расширения нет, считаем как "без расширения"
                    ext = ext.lower() if ext else "(без расширения)"
                    extensions_dict[ext] += 1
                    
                except (OSError, PermissionError):
                    # Пропускаем файлы, к которым нет доступа
                    continue
                except Exception:
                    # Пропускаем другие ошибки
                    continue
                    
    except (OSError, PermissionError) as e:
        raise Exception(f"Ошибка доступа к директории: {str(e)}")
    
    return total_files, total_dirs, file_sizes, extensions_dict


def get_top_files(file_sizes, top_n=5):
    """
    Возвращает топ-N самых больших файлов
    
    Args:
        file_sizes: список кортежей (путь, размер)
        top_n: количество файлов для вывода
        
    Returns:
        list: список кортежей (путь, размер) отсортированных по убыванию размера
    """
    # Сортируем по размеру (по убыванию)
    sorted_files = sorted(file_sizes, key=lambda x: x[1], reverse=True)
    return sorted_files[:top_n]


def print_statistics(directory_path, total_files, total_dirs, top_files, extensions_dict):
    """
    Выводит статистику в консоль
    
    Args:
        directory_path: путь к анализируемой директории
        total_files: общее количество файлов
        total_dirs: общее количество папок
        top_files: список топ файлов
        extensions_dict: словарь с количеством файлов по расширениям
    """
    print("=" * 70)
    print("ФАЙЛОВЫЙ ИНСПЕКТОР")
    print("=" * 70)
    print(f"\nАнализируемая директория: {directory_path}")
    print(f"\nОбщее количество файлов: {total_files}")
    print(f"Общее количество папок: {total_dirs}")
    
    # Топ-5 самых больших файлов
    print("\n" + "-" * 70)
    print(f"Топ-{len(top_files)} самых больших файлов:")
    print("-" * 70)
    
    if top_files:
        for i, (file_path, size) in enumerate(top_files, 1):
            # Делаем путь относительным для удобства чтения
            try:
                relative_path = os.path.relpath(file_path, directory_path)
            except ValueError:
                relative_path = file_path
            print(f"{i}. {relative_path}")
            print(f"   Размер: {format_size(size)}")
    else:
        print("Файлы не найдены")
    
    # Статистика по расширениям
    print("\n" + "-" * 70)
    print("Количество файлов по расширениям:")
    print("-" * 70)
    
    if extensions_dict:
        # Сортируем по количеству файлов (по убыванию)
        sorted_extensions = sorted(extensions_dict.items(), key=lambda x: x[1], reverse=True)
        
        for ext, count in sorted_extensions:
            print(f"{ext:20s} — {count}")
    else:
        print("Файлы не найдены")
    
    print("=" * 70)


def main():
    """Главная функция программы"""
    parser = argparse.ArgumentParser(
        description='Анализирует директорию и выводит статистику о файлах и папках',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        'directory',
        nargs='?',
        default=None,
        help='Путь к директории для анализа (по умолчанию: текущая директория)'
    )
    
    args = parser.parse_args()
    
    # Получаем путь к директории
    if args.directory:
        directory_path = args.directory
    else:
        directory_path = input("Введите путь к директории для анализа (Enter для текущей): ").strip()
        if not directory_path:
            directory_path = os.getcwd()
            print(f"Используется текущая директория: {directory_path}")
    
    # Убираем кавычки, если пользователь их ввел
    directory_path = directory_path.strip('"').strip("'")
    
    # Преобразуем в абсолютный путь
    directory_path = os.path.abspath(os.path.expanduser(directory_path))
    
    # Проверяем существование директории
    if not os.path.exists(directory_path):
        print(f"Ошибка: директория '{directory_path}' не существует!")
        return
    
    if not os.path.isdir(directory_path):
        print(f"Ошибка: '{directory_path}' не является директорией!")
        return
    
    # Анализируем директорию
    try:
        total_files, total_dirs, file_sizes, extensions_dict = analyze_directory(directory_path)
        
        # Получаем топ-5 файлов
        top_files = get_top_files(file_sizes, top_n=5)
        
        # Выводим статистику
        print_statistics(directory_path, total_files, total_dirs, top_files, extensions_dict)
        
    except Exception as e:
        print(f"\nОшибка при анализе директории: {str(e)}")


if __name__ == "__main__":
    main()

