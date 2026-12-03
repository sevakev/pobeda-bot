"""
Middleware проверки доступа
"""

import os
import logging
from typing import Callable, Dict, Any, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery

logger = logging.getLogger(__name__)
OWNER_ID = int(os.getenv("OWNER_ID",
