from aiogram import Dispatcher
from handlers.start import router as start_router
from handlers.menu import router as menu_router
from handlers.cart import router as cart_router
from handlers.order import router as order_router
from handlers.history import router as history_router
from handlers.admin import router as admin_router


def setup_routers(dp: Dispatcher) -> None:
    dp.include_routers(
        start_router,
        menu_router,
        cart_router,
        order_router,
        history_router,
        admin_router,
    )
