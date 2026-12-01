from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

from config import settings
from keyboards import main_menu
from texts import WELCOME

router = Router(name="start")


@router.message(CommandStart())
@router.message(Command("help"))
async def start_handler(message: Message) -> None:
    is_admin = bool(message.from_user and message.from_user.id in settings.admin_ids)
    await message.answer(WELCOME, reply_markup=main_menu(is_admin))


@router.message(F.text == "☎️ Контакты")
async def contacts_handler(message: Message) -> None:
    from texts import CONTACTS
    await message.answer(CONTACTS)
