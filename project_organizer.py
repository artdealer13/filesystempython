#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Организатор проектов - автоматизирует создание структуры нового учебного проекта
"""

import os
import shutil
from pathlib import Path


def get_script_directory():
    """Возвращает директорию, где находится скрипт"""
    return os.path.dirname(os.path.abspath(__file__))


def get_template_directory():
    """Возвращает путь к папке с шаблонами"""
    script_dir = get_script_directory()
    return os.path.join(script_dir, "_templates")


def check_templates_exist(template_dir):
    """
    Проверяет существование папки templates и необходимых файлов
    
    Args:
        template_dir: путь к папке с шаблонами
        
    Returns:
        tuple: (bool, str) - (успех, сообщение об ошибке)
    """
    if not os.path.exists(template_dir):
        return False, f"Ошибка: папка {template_dir} не найдена!"
    
    if not os.path.isdir(template_dir):
        return False, f"Ошибка: {template_dir} не является директорией!"
    
    readme_template = os.path.join(template_dir, "README.template.txt")
    main_template = os.path.join(template_dir, "main.py")
    
    if not os.path.exists(readme_template):
        return False, f"Ошибка: файл {readme_template} не найден!"
    
    if not os.path.exists(main_template):
        return False, f"Ошибка: файл {main_template} не найден!"
    
    if not os.path.isfile(readme_template):
        return False, f"Ошибка: {readme_template} не является файлом!"
    
    if not os.path.isfile(main_template):
        return False, f"Ошибка: {main_template} не является файлом!"
    
    return True, ""


def get_target_directory():
    """
    Предлагает пользователю выбрать директорию для создания проекта
    
    Returns:
        str: путь к выбранной директории
    """
    print("\nВыберите директорию для создания проекта:")
    print("1. Текущая рабочая директория")
    print("2. Указать другую директорию")
    
    choice = input("Ваш выбор (1 или 2): ").strip()
    
    if choice == "2":
        target_dir = input("Введите путь к директории: ").strip()
        # Убираем кавычки, если пользователь их ввел
        target_dir = target_dir.strip('"').strip("'")
        return os.path.abspath(os.path.expanduser(target_dir))
    else:
        return os.getcwd()


def create_project_structure(project_name, target_dir, template_dir):
    """
    Создает структуру проекта
    
    Args:
        project_name: название проекта
        target_dir: целевая директория для создания проекта
        project_dir: путь к создаваемой директории проекта
        
    Returns:
        tuple: (bool, str, str) - (успех, сообщение, путь к проекту)
    """
    project_dir = os.path.join(target_dir, project_name)
    
    try:
        # Проверяем, существует ли проект
        if os.path.exists(project_dir):
            overwrite = input(f"Проект '{project_name}' уже существует. Перезаписать? (да/нет): ").strip().lower()
            if overwrite not in ['да', 'yes', 'y', 'д']:
                return False, "Создание проекта отменено пользователем.", project_dir
            # Удаляем существующий проект
            shutil.rmtree(project_dir)
        
        # Создаем основную папку проекта
        os.makedirs(project_dir, exist_ok=True)
        
        # Создаем подкаталоги
        src_dir = os.path.join(project_dir, "src")
        data_dir = os.path.join(project_dir, "data")
        docs_dir = os.path.join(project_dir, "docs")
        
        os.makedirs(src_dir, exist_ok=True)
        os.makedirs(data_dir, exist_ok=True)
        os.makedirs(docs_dir, exist_ok=True)
        
        # Копируем README.template.txt в корень проекта
        readme_template = os.path.join(template_dir, "README.template.txt")
        readme_target = os.path.join(project_dir, "README.md")
        
        # Читаем шаблон, заменяем {project_name} и записываем
        with open(readme_template, 'r', encoding='utf-8') as f:
            readme_content = f.read().format(project_name=project_name)
        
        with open(readme_target, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        
        # Копируем main.py в папку src
        main_template = os.path.join(template_dir, "main.py")
        main_target = os.path.join(src_dir, "main.py")
        
        # Читаем шаблон, заменяем {project_name} и записываем
        with open(main_template, 'r', encoding='utf-8') as f:
            main_content = f.read().format(project_name=project_name)
        
        with open(main_target, 'w', encoding='utf-8') as f:
            f.write(main_content)
        
        return True, "Структура проекта успешно создана!", project_dir
        
    except PermissionError as e:
        return False, f"Ошибка доступа: нет прав для создания директории. {str(e)}", project_dir
    except OSError as e:
        return False, f"Ошибка операционной системы: {str(e)}", project_dir
    except Exception as e:
        return False, f"Неожиданная ошибка: {str(e)}", project_dir


def print_directory_tree(root_dir, prefix="", is_last=True):
    """
    Рекурсивно выводит дерево директории
    
    Args:
        root_dir: корневая директория
        prefix: префикс для отступов
        is_last: является ли элемент последним в списке
    """
    items = sorted(os.listdir(root_dir))
    dirs = [item for item in items if os.path.isdir(os.path.join(root_dir, item)) and not item.startswith('.')]
    files = [item for item in items if os.path.isfile(os.path.join(root_dir, item)) and not item.startswith('.')]
    
    all_items = dirs + files
    
    for i, item in enumerate(all_items):
        is_item_last = (i == len(all_items) - 1)
        item_path = os.path.join(root_dir, item)
        
        # Выводим текущий элемент
        connector = "└── " if is_item_last else "├── "
        print(f"{prefix}{connector}{item}")
        
        # Если это директория, рекурсивно выводим её содержимое
        if os.path.isdir(item_path):
            extension = "    " if is_item_last else "│   "
            print_directory_tree(item_path, prefix + extension, is_item_last)


def main():
    """Главная функция программы"""
    print("=" * 60)
    print("Организатор проектов")
    print("=" * 60)
    
    # Получаем путь к папке с шаблонами
    template_dir = get_template_directory()
    
    # Проверяем существование шаблонов
    templates_ok, error_msg = check_templates_exist(template_dir)
    if not templates_ok:
        print(f"\n{error_msg}")
        print("Убедитесь, что папка _templates и необходимые файлы существуют.")
        return
    
    # Получаем название проекта
    project_name = input("\nВведите название нового проекта: ").strip()
    
    if not project_name:
        print("Ошибка: название проекта не может быть пустым!")
        return
    
    # Проверяем корректность имени проекта (убираем недопустимые символы)
    invalid_chars = '<>:"/\\|?*'
    if any(char in project_name for char in invalid_chars):
        print(f"Ошибка: название проекта содержит недопустимые символы: {invalid_chars}")
        return
    
    # Выбираем целевую директорию
    try:
        target_dir = get_target_directory()
        
        if not os.path.exists(target_dir):
            print(f"Ошибка: директория {target_dir} не существует!")
            return
        
        if not os.path.isdir(target_dir):
            print(f"Ошибка: {target_dir} не является директорией!")
            return
    except Exception as e:
        print(f"Ошибка при выборе директории: {str(e)}")
        return
    
    # Создаем структуру проекта
    success, message, project_dir = create_project_structure(project_name, target_dir, template_dir)
    
    print(f"\n{message}")
    
    if success:
        print(f"\nПроект создан в: {project_dir}")
        print("\n" + "=" * 60)
        print("Структура проекта:")
        print("=" * 60)
        print(os.path.basename(project_dir))
        print_directory_tree(project_dir)
        print("=" * 60)


if __name__ == "__main__":
    main()

