from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from keyboards import cart_keyboard

router = Router(name="cart")


@router.message(F.text == "🛒 Корзина")
async def show_cart(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    cart = data.get("cart", {})
    if not cart:
        await message.answer("🛒 Корзина пуста.")
        return
    lines = []
    total = 0
    for item in cart.values():
        subtotal = item["price"] * item["quantity"]
        total += subtotal
        lines.append(f'• {item["name"]} × {item["quantity"]} — {subtotal:,} сум'.replace(",", " "))
    await message.answer(
        "🛒 <b>Ваша корзина</b>\n" + "\n".join(lines) +
        f"\n\nИтого: <b>{total:,} сум</b>".replace(",", " "),
        reply_markup=cart_keyboard(),
    )


@router.callback_query(F.data == "clear_cart")
async def clear_cart(callback: CallbackQuery, state: FSMContext) -> None:
    await state.update_data(cart={})
    await callback.message.answer("Корзина очищена.")
    await callback.answer()
