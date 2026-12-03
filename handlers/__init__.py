"""
Регистрация всех роутеров
"""

from aiogram import Dispatcher

from .common import router as common_router
from .new_post import router as new_post_router
from .my_posts import router as my_posts_router
from .admin import router as admin_router
from .addresses import router as addresses_router


def setup_handlers(dp: Dispatcher):
    dp.include_router(common_router)
    dp.include_router(addresses_router)
    dp.include_router(new_post_router)
    dp.include_router(my_posts_router)
    dp.include_router(admin_router)
