#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Анализатор CSV-файлов - анализирует CSV файлы и создает отчет
"""

import os
import csv
import argparse
from pathlib import Path


def analyze_csv_file(csv_file_path):
    """
    Анализирует CSV файл
    
    Args:
        csv_file_path: путь к CSV файлу
        
    Returns:
        dict: статистика файла (rows, cols) или None при ошибке
    """
    try:
        with open(csv_file_path, 'r', encoding='utf-8') as f:
            # Используем csv.Sniffer для автоматического определения разделителя
            sample = f.read(1024)
            f.seek(0)
            sniffer = csv.Sniffer()
            try:
                dialect = sniffer.sniff(sample)
                delimiter = dialect.delimiter
            except:
                # Если не удалось определить, пробуем стандартные разделители
                delimiter = ','
            
            reader = csv.reader(f, delimiter=delimiter)
            
            # Читаем все строки
            rows = list(reader)
            
            if not rows:
                return {'rows': 0, 'cols': 0}
            
            # Количество строк (без заголовка)
            num_rows = len(rows) - 1  # Минус заголовок
            
            # Количество столбцов (из первой строки)
            num_cols = len(rows[0])
            
            return {
                'rows': num_rows,
                'cols': num_cols,
                'total_lines': len(rows)
            }
            
    except UnicodeDecodeError:
        # Пробуем другие кодировки
        for encoding in ['latin-1', 'cp1251', 'iso-8859-1']:
            try:
                with open(csv_file_path, 'r', encoding=encoding) as f:
                    reader = csv.reader(f)
                    rows = list(reader)
                    if not rows:
                        return {'rows': 0, 'cols': 0}
                    return {
                        'rows': len(rows) - 1,
                        'cols': len(rows[0]),
                        'total_lines': len(rows)
                    }
            except:
                continue
        
        print(f"Ошибка: не удалось прочитать файл {csv_file_path} (проблема с кодировкой)")
        return None
        
    except Exception as e:
        print(f"Ошибка при анализе {csv_file_path}: {str(e)}")
        return None


def find_csv_files(directory_path):
    """
    Находит все CSV файлы в директории
    
    Args:
        directory_path: путь к директории
        
    Returns:
        list: список путей к CSV файлам
    """
    csv_files = []
    for root, dirs, files in os.walk(directory_path):
        for file in files:
            if file.lower().endswith('.csv'):
                csv_files.append(os.path.join(root, file))
    return csv_files


def generate_report(csv_analyses, report_path):
    """
    Генерирует отчет в файл
    
    Args:
        csv_analyses: список кортежей (путь, статистика)
        report_path: путь к файлу отчета
    """
    try:
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write("ОТЧЕТ АНАЛИЗА CSV-ФАЙЛОВ\n")
            f.write("=" * 70 + "\n\n")
            
            for csv_path, stats in csv_analyses:
                if stats:
                    f.write(f"Файл: {csv_path}\n")
                    f.write(f"  Строк данных: {stats['rows']}\n")
                    f.write(f"  Столбцов: {stats['cols']}\n")
                    f.write(f"  Всего строк (с заголовком): {stats['total_lines']}\n")
                    f.write("\n")
                else:
                    f.write(f"Файл: {csv_path}\n")
                    f.write(f"  Ошибка при анализе\n")
                    f.write("\n")
            
            # Итоговая статистика
            total_files = len(csv_analyses)
            successful = sum(1 for _, stats in csv_analyses if stats)
            
            f.write("-" * 70 + "\n")
            f.write(f"Всего файлов: {total_files}\n")
            f.write(f"Успешно проанализировано: {successful}\n")
            f.write("=" * 70 + "\n")
        
        return True
    except Exception as e:
        print(f"Ошибка при создании отчета: {str(e)}")
        return False


def main():
    """Главная функция программы"""
    parser = argparse.ArgumentParser(
        description='Анализирует CSV-файлы в директории и создает отчет',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        'directory',
        nargs='?',
        default=os.getcwd(),
        help='Путь к директории для поиска CSV файлов (по умолчанию: текущая директория)'
    )
    parser.add_argument(
        '--report',
        default='report.txt',
        help='Имя файла отчета (по умолчанию: report.txt)'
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
    print("АНАЛИЗАТОР CSV-ФАЙЛОВ")
    print("=" * 70)
    print(f"\nДиректория: {directory_path}")
    
    # Находим CSV файлы
    csv_files = find_csv_files(directory_path)
    
    if not csv_files:
        print("\nCSV-файлы не найдены!")
        return
    
    print(f"\nНайдено CSV-файлов: {len(csv_files)}")
    print("\nАнализ файлов...\n")
    
    # Анализируем каждый файл
    csv_analyses = []
    for csv_file in csv_files:
        print(f"Анализ: {os.path.basename(csv_file)}")
        stats = analyze_csv_file(csv_file)
        
        if stats:
            print(f"  Строк данных: {stats['rows']}, Столбцов: {stats['cols']}")
            csv_analyses.append((csv_file, stats))
        else:
            csv_analyses.append((csv_file, None))
    
    # Генерируем отчет
    report_path = os.path.join(directory_path, args.report)
    if generate_report(csv_analyses, report_path):
        print(f"\nОтчет сохранен в: {report_path}")
    else:
        print("\nОшибка при создании отчета!")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()

