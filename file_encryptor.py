#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Шифровальщик файлов - простой XOR шифратор/дешифратор
"""

import os
import argparse
from pathlib import Path


def xor_encrypt_decrypt(data, key):
    """
    Шифрует/дешифрует данные используя XOR
    
    Args:
        data: байты для шифрования
        key: ключ (байты)
        
    Returns:
        bytes: зашифрованные/расшифрованные данные
    """
    if not key:
        return data
    
    # Повторяем ключ чтобы покрыть все данные
    key_bytes = (key * ((len(data) // len(key)) + 1))[:len(data)]
    
    # XOR операция
    result = bytes(a ^ b for a, b in zip(data, key_bytes))
    return result


def encrypt_file(input_file, output_file, key):
    """
    Шифрует файл
    
    Args:
        input_file: путь к исходному файлу
        output_file: путь к зашифрованному файлу
        key: ключ для шифрования
        
    Returns:
        bool: True если успешно
    """
    try:
        with open(input_file, 'rb') as f_in:
            data = f_in.read()
        
        encrypted_data = xor_encrypt_decrypt(data, key.encode())
        
        with open(output_file, 'wb') as f_out:
            f_out.write(encrypted_data)
        
        return True
        
    except Exception as e:
        print(f"Ошибка при шифровании: {str(e)}")
        return False


def decrypt_file(input_file, output_file, key):
    """
    Дешифрует файл
    
    Args:
        input_file: путь к зашифрованному файлу
        output_file: путь к расшифрованному файлу
        key: ключ для дешифрования
        
    Returns:
        bool: True если успешно
    """
    try:
        with open(input_file, 'rb') as f_in:
            encrypted_data = f_in.read()
        
        decrypted_data = xor_encrypt_decrypt(encrypted_data, key.encode())
        
        with open(output_file, 'wb') as f_out:
            f_out.write(decrypted_data)
        
        return True
        
    except Exception as e:
        print(f"Ошибка при дешифровании: {str(e)}")
        return False


def main():
    """Главная функция программы"""
    parser = argparse.ArgumentParser(
        description='Шифрует/дешифрует файлы используя XOR',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python file_encryptor.py --encrypt file.txt --key mypassword
  python file_encryptor.py --decrypt file.txt.enc --key mypassword
        """
    )
    
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument(
        '--encrypt',
        metavar='FILE',
        help='Зашифровать файл'
    )
    group.add_argument(
        '--decrypt',
        metavar='FILE',
        help='Дешифровать файл'
    )
    
    parser.add_argument(
        '--key',
        required=True,
        help='Ключ для шифрования/дешифрования'
    )
    
    parser.add_argument(
        '--output',
        help='Имя выходного файла (по умолчанию: автоматически)'
    )
    
    args = parser.parse_args()
    
    # Определяем входной файл
    if args.encrypt:
        input_file = args.encrypt
        mode = 'encrypt'
    else:
        input_file = args.decrypt
        mode = 'decrypt'
    
    input_file = os.path.abspath(os.path.expanduser(input_file))
    
    # Проверяем существование файла
    if not os.path.exists(input_file):
        print(f"Ошибка: файл '{input_file}' не существует!")
        return
    
    if not os.path.isfile(input_file):
        print(f"Ошибка: '{input_file}' не является файлом!")
        return
    
    # Определяем выходной файл
    if args.output:
        output_file = os.path.abspath(os.path.expanduser(args.output))
    else:
        if mode == 'encrypt':
            # Добавляем расширение .enc
            output_file = input_file + '.enc'
        else:
            # Убираем расширение .enc если есть
            if input_file.endswith('.enc'):
                output_file = input_file[:-4]
            else:
                output_file = input_file + '.decrypted'
    
    # Проверяем что выходной файл не совпадает с входным
    if os.path.abspath(input_file) == os.path.abspath(output_file):
        print("Ошибка: входной и выходной файлы не могут быть одинаковыми!")
        return
    
    print("=" * 70)
    if mode == 'encrypt':
        print("ШИФРОВАНИЕ ФАЙЛА")
    else:
        print("ДЕШИФРОВАНИЕ ФАЙЛА")
    print("=" * 70)
    print(f"\nВходной файл: {input_file}")
    print(f"Выходной файл: {output_file}")
    
    # Выполняем операцию
    if mode == 'encrypt':
        success = encrypt_file(input_file, output_file, args.key)
        if success:
            file_size = os.path.getsize(output_file)
            print(f"\nФайл успешно зашифрован!")
            print(f"Размер зашифрованного файла: {file_size} байт")
    else:
        success = decrypt_file(input_file, output_file, args.key)
        if success:
            file_size = os.path.getsize(output_file)
            print(f"\nФайл успешно расшифрован!")
            print(f"Размер файла: {file_size} байт")
    
    if not success:
        print("\nОперация завершилась с ошибкой!")
    
    print("\n" + "=" * 70)


if __name__ == "__main__":
    main()

