"""
Middleware проверки доступа
"""

import os
import logging
from typing import Callable, Dict, Any, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery

logger = logging.getLogger(__name__)
OWNER_ID = int(os.getenv("OWNER_ID", "0"))


class AccessMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        db = data.get("db")
        if not db:
            return await handler(event, data)

        if isinstance(event, Message):
            user_id = event.from_user.id
            text = event.text or ""
            if text.startswith("/start"):
                return await handler(event, data)

        elif isinstance(event, CallbackQuery):
            user_id = event.from_user.id
            if event.data and event.data.startswith("access:"):
                return await handler(event, data)
        else:
            return await handler(event, data)

        # Владелец всегда проходит
        if OWNER_ID and user_id == OWNER_ID:
            return await handler(event, data)

        # Проверка в БД
        allowed = await db.is_allowed(user_id)
        if not allowed:
            if isinstance(event, Message):
                await event.answer(
                    "🔒 У вас нет доступа к боту.\n"
                    "Напишите /start чтобы подать заявку."
                )
            elif isinstance(event, CallbackQuery):
                await event.answer("🔒 Нет доступа", show_alert=True)
            return

        return await handler(event, data)
