from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from config import settings
from keyboards import cancel_keyboard, phone_keyboard, main_menu
from states import Checkout

router = Router(name="order")


@router.callback_query(F.data == "checkout")
async def checkout_start(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    if not data.get("cart"):
        await callback.answer("Корзина пуста", show_alert=True)
        return
    await state.set_state(Checkout.customer_name)
    await callback.message.answer("Как к вам обращаться?", reply_markup=cancel_keyboard())
    await callback.answer()


@router.message(F.text == "❌ Отмена")
async def cancel_checkout(message: Message, state: FSMContext) -> None:
    await state.set_state(None)
    await message.answer("Оформление отменено.", reply_markup=main_menu(
        bool(message.from_user and message.from_user.id in settings.admin_ids)
    ))


@router.message(Checkout.customer_name)
async def get_customer_name(message: Message, state: FSMContext) -> None:
    name = (message.text or "").strip()
    if len(name) < 2:
        await message.answer("Введите имя (не менее 2 символов).")
        return
    await state.update_data(customer_name=name)
    await state.set_state(Checkout.phone)
    await message.answer("Отправьте номер телефона кнопкой или введите его:", reply_markup=phone_keyboard())


@router.message(Checkout.phone)
async def get_phone(message: Message, state: FSMContext) -> None:
    phone = message.contact.phone_number if message.contact else (message.text or "").strip()
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) < 9:
        await message.answer("Проверьте номер телефона и отправьте ещё раз.")
        return
    await state.update_data(phone=phone)
    await state.set_state(Checkout.address)
    await message.answer("Введите адрес доставки:", reply_markup=cancel_keyboard())


@router.message(Checkout.address)
async def get_address(message: Message, state: FSMContext) -> None:
    address = (message.text or "").strip()
    if len(address) < 5:
        await message.answer("Укажите полный адрес доставки.")
        return
    await state.update_data(address=address)
    await state.set_state(Checkout.comment)
    await message.answer("Комментарий к заказу? Напишите его или отправьте «-», если комментария нет.")


@router.message(Checkout.comment)
async def get_comment(message: Message, state: FSMContext, db) -> None:
    comment = (message.text or "").strip()
    data = await state.get_data()
    cart = data.get("cart", {})
    if not cart:
        await state.clear()
        await message.answer("Корзина пуста. Начните заказ заново.")
        return
    items = list(cart.values())
    order_id = await db.create_order(
        user_id=message.from_user.id,
        customer_name=data["customer_name"],
        phone=data["phone"],
        address=data["address"],
        comment="" if comment == "-" else comment,
        items=items,
    )
    total = sum(item["price"] * item["quantity"] for item in items)
    await state.clear()
    await message.answer(
        f"✅ <b>Заказ №{order_id} принят!</b>\n"
        f"Сумма: <b>{total:,} сум</b>\n"
        "Мы свяжемся с вами для подтверждения.".replace(",", " "),
        reply_markup=main_menu(bool(message.from_user.id in settings.admin_ids)),
    )
    for admin_id in settings.admin_ids:
        try:
            summary = "\n".join(
                f'• {item["name"]} × {item["quantity"]}' for item in items
            )
            await message.bot.send_message(
                admin_id,
                f"🆕 <b>Заказ №{order_id}</b>\n{summary}\n"
                f'Клиент: {data["customer_name"]}\nТелефон: {data["phone"]}\n'
                f'Адрес: {data["address"]}\nСумма: {total:,} сум'.replace(",", " "),
            )
        except Exception:
            pass
