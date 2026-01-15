#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Поиск по содержимому - аналог grep для поиска строк в текстовых файлах
"""

import os
import argparse
from pathlib import Path


def is_text_file(file_path):
    """
    Проверяет является ли файл текстовым
    
    Args:
        file_path: путь к файлу
        
    Returns:
        bool: True если файл текстовый
    """
    # Расширения, которые считаем бинарными
    binary_extensions = {
        '.exe', '.dll', '.so', '.dylib', '.bin',
        '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.ico',
        '.mp3', '.mp4', '.avi', '.mov', '.wmv',
        '.zip', '.rar', '.7z', '.tar', '.gz',
        '.pdf', '.doc', '.docx', '.xls', '.xlsx',
        '.pyc', '.pyo', '.pyd', '.class'
    }
    
    _, ext = os.path.splitext(file_path.lower())
    if ext in binary_extensions:
        return False
    
    return True


def search_in_file(file_path, search_string, case_sensitive=False):
    """
    Ищет строку в файле
    
    Args:
        file_path: путь к файлу
        search_string: строка для поиска
        case_sensitive: чувствительность к регистру
        
    Returns:
        list: список кортежей (номер_строки, содержимое_строки) или None при ошибке
    """
    if not is_text_file(file_path):
        return None
    
    matches = []
    
    # Пробуем разные кодировки
    encodings = ['utf-8', 'latin-1', 'cp1251', 'iso-8859-1']
    
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                for line_num, line in enumerate(f, 1):
                    # Проверяем совпадение
                    search_line = line if case_sensitive else line.lower()
                    search_pattern = search_string if case_sensitive else search_string.lower()
                    
                    if search_pattern in search_line:
                        matches.append((line_num, line.rstrip('\n\r')))
            
            # Если успешно прочитали, выходим
            return matches if matches else []
            
        except UnicodeDecodeError:
            # Пробуем следующую кодировку
            continue
        except Exception as e:
            # Другие ошибки (например, PermissionError) - возвращаем None
            return None
    
    # Если ни одна кодировка не подошла - файл бинарный
    return None


def search_in_directory(directory_path, search_string, case_sensitive=False):
    """
    Ищет строку во всех текстовых файлах директории
    
    Args:
        directory_path: путь к директории
        search_string: строка для поиска
        case_sensitive: чувствительность к регистру
        
    Returns:
        dict: словарь {путь_к_файлу: [(номер_строки, строка), ...]}
    """
    results = {}
    
    for root, dirs, files in os.walk(directory_path):
        for file in files:
            file_path = os.path.join(root, file)
            matches = search_in_file(file_path, search_string, case_sensitive)
            
            if matches is not None and matches:
                # Сохраняем относительный путь для удобства
                try:
                    rel_path = os.path.relpath(file_path, directory_path)
                except ValueError:
                    rel_path = file_path
                results[rel_path] = matches
    
    return results


def main():
    """Главная функция программы"""
    parser = argparse.ArgumentParser(
        description='Поиск строки в текстовых файлах (аналог grep)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python content_search.py "import os" /path/to/directory
  python content_search.py "TODO" . --case-sensitive
        """
    )
    parser.add_argument(
        'search_string',
        help='Строка для поиска'
    )
    parser.add_argument(
        'directory',
        nargs='?',
        default=os.getcwd(),
        help='Директория для поиска (по умолчанию: текущая)'
    )
    parser.add_argument(
        '--case-sensitive',
        action='store_true',
        help='Учитывать регистр при поиске'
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
    print("ПОИСК ПО СОДЕРЖИМОМУ")
    print("=" * 70)
    print(f"\nДиректория: {directory_path}")
    print(f"Строка поиска: '{args.search_string}'")
    print(f"Регистр: {'учитывается' if args.case_sensitive else 'не учитывается'}")
    print("\nПоиск...\n")
    
    # Ищем
    results = search_in_directory(directory_path, args.search_string, args.case_sensitive)
    
    if not results:
        print("Совпадений не найдено.")
        print("\n" + "=" * 70)
        return
    
    # Выводим результаты
    total_matches = 0
    for file_path, matches in results.items():
        print(f"{file_path}:")
        for line_num, line_content in matches:
            print(f"  {line_num}: {line_content}")
            total_matches += 1
        print()
    
    print("-" * 70)
    print(f"Найдено совпадений: {total_matches} в {len(results)} файлах")
    print("=" * 70)


if __name__ == "__main__":
    main()

