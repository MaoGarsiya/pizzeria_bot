# Pizzeria Telegram Bot

Учебный Telegram-бот пиццерии на **Python 3.11+**, **Aiogram 3** и **SQLite**.

## Реализовано

- `/start` и `/help`, главное меню и контакты.
- Каталог пиццы с описанием и ценой.
- Корзина пользователя с добавлением и очисткой позиций.
- Пошаговое оформление заказа на FSM: имя → телефон → адрес → комментарий.
- Сохранение клиентов, меню, заказов и состава заказа в SQLite.
- История заказов пользователя.
- Административный просмотр заказов и смена статуса.
- Разделение логики на routers и отдельные модули.

## Структура

```text
pizzeria_bot/
├── handlers/
│   ├── __init__.py
│   ├── admin.py
│   ├── cart.py
│   ├── history.py
│   ├── menu.py
│   ├── order.py
│   └── start.py
├── .env.example
├── .gitignore
├── config.py
├── database.py
├── keyboards.py
├── main.py
├── requirements.txt
├── states.py
└── texts.py
```

## Установка в Windows / PyCharm

1. Установите Python 3.11 или новее.
2. Откройте папку проекта в PyCharm.
3. Откройте терминал PyCharm в корне проекта.
4. Создайте виртуальное окружение:

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

5. Установите зависимости:

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

6. Скопируйте `.env.example` в `.env` и заполните `token` (именно так, маленькими буквами).
   Токен получите у [@BotFather](https://t.me/BotFather).
7. В `ADMIN_IDS` укажите Telegram ID администратора. Несколько ID разделяйте запятыми.
8. Запустите:

   ```powershell
   python main.py
   ```

База `pizzeria.db` создаётся автоматически при первом запуске. Стартовое меню добавляется автоматически.

## Команды и сценарии

- `/start` — открыть главное меню.
- `/help` — подсказка и главное меню.
- `/orders` — список заказов для администратора.
- «🍕 Меню» — каталог.
- «🛒 Корзина» — состав и сумма корзины.
- «📦 Мои заказы» — история заказов.
- «☎️ Контакты» — контактная информация.

## Перед реальным запуском

Замените демонстрационные контакты в `texts.py`, проверьте цены и меню в `database.py`.
Для production-развёртывания добавьте логирование ошибок, резервное копирование БД,
настройку часового пояса и отдельную процедуру управления ассортиментом.

## Загрузка на GitHub

В терминале перейдите в папку проекта:

```powershell
cd C:\путь\к\pizzeria_bot
git init
git add .
git commit -m "Create pizzeria Telegram bot"
git branch -M main
git remote add origin https://github.com/MaoGarsiya/pizzeria_bot.git
git push -u origin main
```

Если `origin` уже настроен, не добавляйте его повторно. Проверьте:

```powershell
git remote -v
git status
```

Если удалённый репозиторий уже содержит README или другие коммиты, сначала получите изменения:

```powershell
git pull origin main --rebase
```

При конфликте Git остановится и попросит разрешить его. Не используйте `git push --force`,
если не хотите намеренно перезаписать историю удалённого репозитория.

Файл `.env` намеренно исключён из Git. Загружайте `.env.example`, но никогда не публикуйте токен бота.
