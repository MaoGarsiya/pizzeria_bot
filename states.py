from aiogram.fsm.state import State, StatesGroup


class Checkout(StatesGroup):
    customer_name = State()
    phone = State()
    address = State()
    comment = State()
    confirmation = State()
