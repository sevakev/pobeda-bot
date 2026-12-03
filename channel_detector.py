"""
Автоопределение канала: бот ловит событие my_chat_member
когда его добавляют в канал как администратора.
"""

import logging
import os
import json

logger = logging.getLogger(__name__)
CHANNEL_FILE = "channel.json"


def load_channel_id() -> str | None:
    """Загрузить сохранённый ID канала"""
    # Сначала из файла (сохранённый при прошлом запуске)
    if os.path.exists(CHANNEL_FILE):
        try:
            with open(CHANNEL_FILE, "r") as f:
                data = json.load(f)
                return str(data.get("channel_id", ""))
        except Exception:
            pass
    # Потом из .env
    env_val = os.getenv("CHANNEL_ID", "").strip()
    return env_val if env_val else None


def save_channel_id(channel_id: str):
    """Сохранить ID канала в файл"""
    try:
        with open(CHANNEL_FILE, "w") as f:
            json.dump({"channel_id": channel_id}, f)
        logger.info(f"Канал сохранён: {channel_id}")
    except Exception as e:
        logger.error(f"Не удалось сохранить канал: {e}")
