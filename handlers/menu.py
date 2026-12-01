from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from keyboards import menu_keyboard, product_keyboard

router = Router(name="menu")


@router.message(F.text == "🍕 Меню")
async def show_menu(message: Message, db) -> None:
    products = await db.get_menu()
    if not products:
        await message.answer("Меню пока пусто.")
        return
    await message.answer("🍕 <b>Наше меню</b>\\nВыберите пиццу:", reply_markup=menu_keyboard(products))


@router.callback_query(F.data.startswith("product:"))
async def show_product(callback: CallbackQuery, db) -> None:
    product_id = int(callback.data.split(":")[1])
    product = await db.get_product(product_id)
    if not product:
        await callback.answer("Позиция больше недоступна", show_alert=True)
        return
    text = (
        f'🍕 <b>{product["name"]}</b>\\n{product["description"]}\\n'
        f'Цена: <b>{product["price"]:,} сум</b>'.replace(",", " ")
    )
    await callback.message.answer(text, reply_markup=product_keyboard(product_id))
    await callback.answer()


@router.callback_query(F.data.startswith("add:"))
async def add_to_cart(callback: CallbackQuery, db, state: FSMContext) -> None:
    product_id = int(callback.data.split(":")[1])
    product = await db.get_product(product_id)
    if not product:
        await callback.answer("Позиция недоступна", show_alert=True)
        return

    data = await state.get_data()
    cart = data.get("cart", {})
    key = str(product_id)
    if key in cart:
        cart[key]["quantity"] += 1
    else:
        cart[key] = {
            "name": product["name"],
            "price": product["price"],
            "quantity": 1,
        }
    await state.update_data(cart=cart)
    await callback.answer(f'{product["name"]} добавлена в корзину')
