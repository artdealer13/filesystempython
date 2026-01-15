#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Быстрая проверка всех утилит"""

import subprocess
import sys

utilities = [
    ("file_inspector.py", ["python", "file_inspector.py", "sandbox/"]),
    ("garbage_cleaner.py", ["python", "garbage_cleaner.py", "sandbox/", "--dry-run"]),
    ("csv_analyzer.py", ["python", "csv_analyzer.py", "sandbox/"]),
    ("content_search.py", ["python", "content_search.py", "Test", "sandbox/"]),
]

print("="*70)
print("БЫСТРАЯ ПРОВЕРКА УТИЛИТ")
print("="*70)

for name, cmd in utilities:
    print(f"\nТест: {name}")
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✓ OK")
        else:
            print(f"✗ Ошибка: {result.stderr[:100]}")
    except subprocess.TimeoutExpired:
        print("✗ Timeout")
    except Exception as e:
        print(f"✗ {e}")

print("\n" + "="*70)

