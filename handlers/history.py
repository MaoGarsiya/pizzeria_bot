from aiogram import Router, F
from aiogram.types import Message

router = Router(name="history")


@router.message(F.text == "📦 Мои заказы")
async def order_history(message: Message, db) -> None:
    orders = await db.get_user_orders(message.from_user.id)
    if not orders:
        await message.answer("У вас пока нет заказов.")
        return
    for order in orders:
        items = await db.get_order_details(order["id"])
        details = "\n".join(
            f'• {item["product_name"]} × {item["quantity"]} — '
            f'{item["unit_price"] * item["quantity"]:,} сум'.replace(",", " ")
            for item in items
        )
        await message.answer(
            f'📦 <b>Заказ №{order["id"]}</b>\n{details}\n'
            f'Сумма: <b>{order["total"]:,} сум</b>\n'
            f'Статус: {order["status"]}\nДата: {order["created_at"]}'.replace(",", " ")
        )
