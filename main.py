import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from dotenv import load_dotenv

from config import settings
from database import Database
from handlers import setup_routers

# Загружаем настройки из файла .env
load_dotenv()
MY_TOKEN = os.getenv("token")


async def main():
    # Проверяем, что токен указан
    if not MY_TOKEN:
        raise ValueError("Не найден токен. Добавьте token=... в файл .env")

    # Создаём бота и диспетчер
    bot = Bot(token=MY_TOKEN)
    dp = Dispatcher()

    # Включаем вывод сообщений о работе бота
    logging.basicConfig(level=logging.INFO)

    # Подключаем базу данных
    db = Database(settings.database_path)
    await db.connect()
    await db.seed_menu()
    dp["db"] = db

    # Подключаем обработчики команд и кнопок
    setup_routers(dp)

    try:
        await dp.start_polling(bot)
    finally:
        await db.close()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
