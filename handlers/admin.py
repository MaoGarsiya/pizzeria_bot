from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery

from config import settings
from keyboards import admin_order_keyboard

router = Router(name="admin")


def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids


@router.message(Command("orders"))
@router.message(F.text == "🛠 Заказы (админ)")
async def admin_orders(message: Message, db) -> None:
    if not is_admin(message.from_user.id):
        await message.answer("Доступ запрещён.")
        return
    orders = await db.get_all_orders()
    if not orders:
        await message.answer("Заказов пока нет.")
        return
    for order in orders:
        await message.answer(
            f'🧾 <b>Заказ №{order["id"]}</b>\n'
            f'Клиент: {order["customer_name"]} ({order["user_id"]})\n'
            f'Телефон: {order["phone"]}\nАдрес: {order["address"]}\n'
            f'Сумма: {order["total"]:,} сум\nСтатус: {order["status"]}'.replace(",", " "),
            reply_markup=admin_order_keyboard(order["id"]),
        )


@router.callback_query(F.data.startswith("status:"))
async def update_status(callback: CallbackQuery, db) -> None:
    if not is_admin(callback.from_user.id):
        await callback.answer("Доступ запрещён", show_alert=True)
        return
    _, order_id, status = callback.data.split(":", 2)
    await db._db().execute("UPDATE orders SET status=? WHERE id=?", (status, int(order_id)))
    await db._db().commit()
    await callback.answer("Статус обновлён")
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"Статус заказа №{order_id}: <b>{status}</b>")
