# 📤 Инструкция по отправке проекта в GitHub

## Шаг 1: Создание репозитория на GitHub

1. Откройте браузер и перейдите на [GitHub.com](https://github.com)
2. Войдите в свой аккаунт (или создайте новый, если его нет)
3. Нажмите кнопку **"+"** в правом верхнем углу → **"New repository"**
4. Заполните форму:
   - **Repository name**: `filesystempython` (или любое другое имя)
   - **Description**: `15 утилит для работы с файловой системой Python - учебный проект`
   - **Visibility**: выберите Public или Private
   - ⚠️ **НЕ** ставьте галочки "Add a README file", "Add .gitignore", "Choose a license" (все уже есть)
5. Нажмите **"Create repository"**

## Шаг 2: Подключение локального репозитория к GitHub

После создания репозитория GitHub покажет вам команды. Выполните следующие команды:

```bash
cd /Users/kate/filesystempython

# Добавьте remote (замените YOUR_USERNAME на ваш username на GitHub)
git remote add origin https://github.com/YOUR_USERNAME/filesystempython.git

# Переименуйте ветку в main (если нужно)
git branch -M main

# Отправьте код на GitHub
git push -u origin main
```

### Если используете SSH:

```bash
git remote add origin git@github.com:YOUR_USERNAME/filesystempython.git
git branch -M main
git push -u origin main
```

## Шаг 3: Настройка Git (если еще не сделано)

Если Git запросит ваши данные, выполните:

```bash
git config --global user.name "Новихин Максим Сергеевич"
git config --global user.email "your.email@example.com"
```

## Шаг 4: Проверка

После выполнения команд откройте ваш репозиторий на GitHub в браузере. Вы должны увидеть все файлы, включая красивый README.md с описанием проекта.

---

## 📋 Чек-лист перед отправкой

- [x] Создан README.md с описанием проекта
- [x] Создан .gitignore
- [x] Инициализирован Git репозиторий
- [x] Все файлы добавлены и закоммичены
- [ ] Репозиторий создан на GitHub
- [ ] Локальный репозиторий подключен к GitHub
- [ ] Код отправлен на GitHub

---

## 🔄 Обновление репозитория в будущем

Если вы внесете изменения, используйте:

```bash
git add .
git commit -m "Описание изменений"
git push
```

---

## 💡 Полезные ссылки

- [GitHub Docs](https://docs.github.com)
- [Git Handbook](https://guides.github.com/introduction/git-handbook/)
- [Markdown Guide](https://www.markdownguide.org/)

---

**Удачи с вашим проектом! 🚀**

