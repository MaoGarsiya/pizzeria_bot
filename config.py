import os

from dotenv import load_dotenv

load_dotenv()

# Путь к файлу базы данных
DATABASE_PATH = os.getenv("DATABASE_PATH", "pizzeria.db")

# Telegram ID администраторов
ADMIN_IDS = tuple(
    int(user_id.strip())
    for user_id in os.getenv("ADMIN_IDS", "").split(",")
    if user_id.strip().isdigit()
)


class Settings:
    database_path = DATABASE_PATH
    admin_ids = ADMIN_IDS


settings = Settings()
