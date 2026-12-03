"""
Планировщик публикаций на основе APScheduler
"""

import logging
from datetime import datetime
from typing import Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.executors.asyncio import AsyncIOExecutor
from aiogram import Bot
from aiogram.types import InputMediaPhoto

from database import Database

logger = logging.getLogger(__name__)


class PostScheduler:
    def __init__(self, bot: Bot, db: Database, channel_id):
        self.bot = bot
        self.db = db
        # channel_id может быть строкой или callable (геттер)
        self._channel_id_getter = channel_id if callable(channel_id) else lambda: channel_id

        jobstores = {
            "default": SQLAlchemyJobStore(url="sqlite:///scheduler.db")
        }
        executors = {
            "default": AsyncIOExecutor()
        }
        # Создаём планировщик ЗДЕСЬ, до любых вызовов
        self._scheduler = AsyncIOScheduler(
            jobstores=jobstores,
            executors=executors,
            timezone="Europe/Moscow"
        )

    @property
    def channel_id(self):
        return self._channel_id_getter()

    def start(self):
        self._scheduler.start()
        logger.info("Планировщик запущен")

    def shutdown(self):
        if self._scheduler.running:
            self._scheduler.shutdown(wait=False)

    async def restore_jobs(self):
        """Восстановить задачи из БД при перезапуске"""
        posts = await self.db.get_scheduled_posts()
        now = datetime.now()
        restored = 0
        for post in posts:
            scheduled_at = datetime.strptime(post["scheduled_at"], "%Y-%m-%d %H:%M:%S")
            if scheduled_at <= now:
                logger.info(f"Просроченный пост #{post['id']}, публикую сейчас")
                await self._publish_post(post["id"])
            else:
                self._schedule_job(post["id"], scheduled_at, post.get("job_id"))
                restored += 1
        if restored:
            logger.info(f"Восстановлено задач: {restored}")

    def _schedule_job(self, post_id: int, run_at: datetime, job_id: Optional[str] = None):
        jid = job_id or f"post_{post_id}"
        try:
            self._scheduler.remove_job(jid)
        except Exception:
            pass
        self._scheduler.add_job(
            self._publish_post,
            "date",
            run_date=run_at,
            args=[post_id],
            id=jid,
            replace_existing=True,
            misfire_grace_time=300,
        )
        return jid

    async def schedule_post(self, post_id: int, run_at: datetime) -> str:
        job_id = f"post_{post_id}"
        self._schedule_job(post_id, run_at, job_id)
        await self.db.update_post_schedule(post_id, run_at, job_id)
        logger.info(f"Запланирован пост #{post_id} на {run_at}")
        return job_id

    async def cancel_job(self, post_id: int):
        job_id = f"post_{post_id}"
        try:
            self._scheduler.remove_job(job_id)
        except Exception:
            pass
        await self.db.cancel_post(post_id)

    async def publish_now(self, post_id: int):
        await self._publish_post(post_id)

    async def _publish_post(self, post_id: int):
        """Опубликовать пост в канал"""
        post = await self.db.get_post(post_id)
        if not post:
            logger.error(f"Пост #{post_id} не найден")
            return
        if post["status"] == "published":
            logger.warning(f"Пост #{post_id} уже опубликован, пропускаю")
            return
        if post["status"] == "cancelled":
            logger.info(f"Пост #{post_id} отменён, пропускаю")
            return

        cid = self.channel_id
        if not cid:
            logger.error(f"Канал не настроен! Пост #{post_id} не опубликован.")
            return

        try:
            photos = post["photos"]
            caption = post["caption"]

            if len(photos) == 1:
                msg = await self.bot.send_photo(
                    chat_id=cid,
                    photo=photos[0],
                    caption=caption,
                )
                channel_msg_id = msg.message_id
            else:
                media = [
                    InputMediaPhoto(media=p, caption=caption if i == 0 else None)
                    for i, p in enumerate(photos)
                ]
                msgs = await self.bot.send_media_group(
                    chat_id=cid,
                    media=media,
                )
                channel_msg_id = msgs[0].message_id

            await self.db.update_post_status(
                post_id,
                "published",
                channel_msg_id=channel_msg_id,
                published_at=datetime.now(),
            )
            logger.info(f"Пост #{post_id} опубликован, msg_id={channel_msg_id}")

        except Exception as e:
            logger.error(f"Ошибка публикации поста #{post_id}: {e}")
            await self.db.update_post_status(post_id, "failed")
