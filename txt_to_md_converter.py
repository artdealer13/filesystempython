#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Конвертер текстовых файлов - конвертирует .txt файлы в .md (Markdown)
"""

import os
import argparse
from pathlib import Path


def convert_txt_to_md(txt_file_path, preserve_original=False):
    """
    Конвертирует .txt файл в .md файл
    
    Args:
        txt_file_path: путь к .txt файлу
        preserve_original: сохранять ли оригинальный файл
        
    Returns:
        str: путь к созданному .md файлу или None при ошибке
    """
    try:
        # Читаем содержимое .txt файла
        with open(txt_file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Получаем имя файла без расширения для заголовка
        file_name = os.path.splitext(os.path.basename(txt_file_path))[0]
        
        # Создаём содержимое .md файла с заголовком
        md_content = f"# {file_name}\n\n{content}"
        
        # Формируем путь к .md файлу
        md_file_path = os.path.splitext(txt_file_path)[0] + '.md'
        
        # Записываем .md файл
        with open(md_file_path, 'w', encoding='utf-8') as f:
            f.write(md_content)
        
        # Удаляем оригинальный файл если нужно
        if not preserve_original:
            os.remove(txt_file_path)
        
        return md_file_path
        
    except (OSError, PermissionError, UnicodeDecodeError) as e:
        print(f"Ошибка при конвертации {txt_file_path}: {str(e)}")
        return None


def find_and_convert_txt_files(directory_path, preserve_original=False):
    """
    Находит все .txt файлы и конвертирует их в .md
    
    Args:
        directory_path: путь к директории для поиска
        preserve_original: сохранять ли оригинальные файлы
        
    Returns:
        tuple: (найдено, успешно конвертировано)
    """
    txt_files = []
    
    # Находим все .txt файлы
    for root, dirs, files in os.walk(directory_path):
        for file in files:
            if file.lower().endswith('.txt'):
                txt_file_path = os.path.join(root, file)
                txt_files.append(txt_file_path)
    
    if not txt_files:
        return 0, 0
    
    converted_count = 0
    
    print(f"Найдено .txt файлов: {len(txt_files)}")
    
    for txt_file in txt_files:
        md_file = convert_txt_to_md(txt_file, preserve_original=preserve_original)
        if md_file:
            converted_count += 1
            action = "Конвертирован" if not preserve_original else "Создан .md (оригинал сохранён)"
            print(f"  [{action}] {txt_file} -> {md_file}")
    
    return len(txt_files), converted_count


def main():
    """Главная функция программы"""
    parser = argparse.ArgumentParser(
        description='Конвертирует .txt файлы в .md (Markdown) формат',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        'directory',
        nargs='?',
        default=os.getcwd(),
        help='Путь к директории для поиска .txt файлов (по умолчанию: текущая директория)'
    )
    parser.add_argument(
        '--preserve-original',
        action='store_true',
        help='Сохранять оригинальные .txt файлы (по умолчанию: удаляются)'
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
    print("КОНВЕРТЕР ТЕКСТОВЫХ ФАЙЛОВ")
    print("=" * 70)
    print(f"\nДиректория: {directory_path}")
    
    if args.preserve_original:
        print("Режим: сохранение оригинальных файлов")
    else:
        print("Режим: удаление оригинальных файлов после конвертации")
    
    print("\nПоиск и конвертация .txt файлов...\n")
    
    # Конвертируем файлы
    found, converted = find_and_convert_txt_files(
        directory_path,
        preserve_original=args.preserve_original
    )
    
    print("\n" + "-" * 70)
    print(f"Результаты:")
    print(f"  Найдено .txt файлов: {found}")
    print(f"  Успешно конвертировано: {converted}")
    print("=" * 70)


if __name__ == "__main__":
    main()

