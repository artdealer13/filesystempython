#!/bin/bash
# Скрипт для отправки проекта на GitHub

echo "=========================================="
echo "ОТПРАВКА ПРОЕКТА НА GITHUB"
echo "=========================================="
echo ""

# Цвета для вывода
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Проверяем, настроен ли remote
if git remote -v | grep -q origin; then
    echo -e "${GREEN}✓ Remote 'origin' уже настроен${NC}"
    git remote -v
    echo ""
    echo "Отправляем изменения..."
    git push -u origin main
else
    echo -e "${YELLOW}Remote 'origin' не настроен.${NC}"
    echo ""
    echo "ШАГ 1: Создайте репозиторий на GitHub:"
    echo "  1. Откройте https://github.com/new"
    echo "  2. Repository name: filesystempython"
    echo "  3. Description: 15 утилит для работы с файловой системой Python"
    echo "  4. Выберите Public или Private"
    echo "  5. НЕ добавляйте README, .gitignore или license (все уже есть)"
    echo "  6. Нажмите 'Create repository'"
    echo ""
    read -p "Введите ваш GitHub username: " GITHUB_USERNAME
    
    if [ -z "$GITHUB_USERNAME" ]; then
        echo "Ошибка: username не может быть пустым!"
        exit 1
    fi
    
    echo ""
    echo "ШАГ 2: Добавляем remote и отправляем код..."
    
    # Добавляем remote
    git remote add origin https://github.com/${GITHUB_USERNAME}/filesystempython.git
    
    echo -e "${GREEN}✓ Remote добавлен${NC}"
    echo ""
    
    # Отправляем код
    echo "Отправляем код на GitHub..."
    git push -u origin main
    
    if [ $? -eq 0 ]; then
        echo ""
        echo -e "${GREEN}=========================================="
        echo "✓ ПРОЕКТ УСПЕШНО ОТПРАВЛЕН НА GITHUB!"
        echo "==========================================${NC}"
        echo ""
        echo "Ваш репозиторий: https://github.com/${GITHUB_USERNAME}/filesystempython"
    else
        echo ""
        echo -e "${YELLOW}Возможные проблемы:${NC}"
        echo "  1. Репозиторий еще не создан на GitHub"
        echo "  2. Неправильный username"
        echo "  3. Нужна аутентификация (используйте GitHub CLI или Personal Access Token)"
        echo ""
        echo "Для HTTPS с токеном:"
        echo "  git remote set-url origin https://<TOKEN>@github.com/${GITHUB_USERNAME}/filesystempython.git"
        echo ""
        echo "Для SSH:"
        echo "  git remote set-url origin git@github.com:${GITHUB_USERNAME}/filesystempython.git"
    fi
fi

