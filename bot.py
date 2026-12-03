"""
Telegram-бот для ломбарда «Победа»
"""

import asyncio
import logging
import os
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import ChatMemberUpdated, Message

from database import Database
from scheduler import PostScheduler
from handlers import setup_handlers
from channel_detector import load_channel_id, save_channel_id
from middleware import AccessMiddleware

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("bot.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

_channel_id = None


def get_channel_id():
    return _channel_id


def set_channel_id(cid: str):
    global _channel_id
    _channel_id = cid
    save_channel_id(cid)
    logger.info(f"Канал установлен: {cid}")


async def main():
    global _channel_id

    bot_token = os.getenv("BOT_TOKEN")
    if not bot_token:
        raise ValueError("BOT_TOKEN не установлен")

    _channel_id = load_channel_id()
    if _channel_id:
        logger.info(f"Канал загружен: {_channel_id}")
    else:
        logger.info("Канал не настроен. Добавьте бота в канал как администратора.")

    bot = Bot(
        token=bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )

    db = Database("pawnshop.db")
    await db.init()

    scheduler = PostScheduler(bot, db, lambda: get_channel_id())
    await scheduler.restore_jobs()
    scheduler.start()

    dp = Dispatcher()
    dp["db"] = db
    dp["scheduler"] = scheduler
    dp["channel_id"] = get_channel_id()

    # Подключаем middleware — проверка доступа для всех входящих
    dp.message.middleware(AccessMiddleware())
    dp.callback_query.middleware(AccessMiddleware())

    # Автоопределение канала
    @dp.my_chat_member()
    async def on_my_chat_member(event: ChatMemberUpdated):
        chat = event.chat
        new_status = event.new_chat_member.status
        if chat.type == "channel" and new_status in ("administrator", "member"):
            cid = str(chat.id)
            set_channel_id(cid)
            owner_id = int(os.getenv("OWNER_ID", "0"))
            if owner_id:
                try:
                    await bot.send_message(
                        owner_id,
                        f"✅ <b>Канал подключён!</b>\n\n"
                        f"📢 <b>{chat.title}</b>\n"
                        f"🆔 <code>{cid}</code>"
                    )
                except Exception:
                    pass

    @dp.message(F.text == "/channel")
    async def cmd_channel(message: Message):
        cid = get_channel_id()
        if cid:
            await message.answer(f"📢 Текущий канал: <code>{cid}</code>")
        else:
            await message.answer(
                "⚠️ Канал не подключён!\n\n"
                "Добавьте бота в канал как администратора."
            )

    setup_handlers(dp)

    logger.info("Бот запущен")
    try:
        await dp.start_polling(
            bot,
            allowed_updates=["message", "callback_query", "my_chat_member"]
        )
    finally:
        scheduler.shutdown()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
