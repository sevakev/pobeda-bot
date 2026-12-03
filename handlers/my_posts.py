"""
Просмотр, управление своими постами
"""

import logging
from datetime import datetime, timedelta
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from database import Database
from formatter import short_post_info
from keyboards import kb_post_actions, kb_main, kb_schedule, kb_confirm
from scheduler import PostScheduler
from states import RescheduleStates

logger = logging.getLogger(__name__)
router = Router()

# ─── Мои объявления ───────────────────────────────────────────────────────────

@router.message(F.text == "📋 Мои объявления")
async def my_posts(message: Message, db: Database):
    posts = await db.get_user_posts(message.from_user.id)
    if not posts:
        await message.answer("📭 У вас пока нет объявлений.")
        return

    published = [p for p in posts if p["status"] == "published"]
    scheduled = [p for p in posts if p["status"] == "scheduled"]
    cancelled = [p for p in posts if p["status"] == "cancelled"]

    lines = ["<b>📋 Ваши объявления</b>\n"]

    if scheduled:
        lines.append("🗓 <b>Запланированные:</b>")
        for p in scheduled[:5]:
            dt = p.get("scheduled_at", "?")
            lines.append(f"  • {short_post_info(p)} | {dt}")
        lines.append("")

    if published:
        lines.append("✅ <b>Опубликованные:</b>")
        for p in published[:10]:
            lines.append(f"  • {short_post_info(p)}")
        lines.append("")

    if cancelled:
        lines.append(f"❌ Отменённых: {len(cancelled)}")

    await message.answer("\n".join(lines))

    # Кнопки для запланированных
    if scheduled:
        await message.answer(
            "Для управления запланированными публикациями:",
            reply_markup=_kb_scheduled_list(scheduled)
        )


def _kb_scheduled_list(posts: list):
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    builder = InlineKeyboardBuilder()
    for p in posts[:5]:
        name = f"{p['brand']} {p['model']}"
        dt = p.get("scheduled_at", "")[:16] if p.get("scheduled_at") else ""
        builder.button(
            text=f"🗓 {name} | {dt}",
            callback_data=f"viewpost:{p['id']}"
        )
    builder.adjust(1)
    return builder.as_markup()


# ─── Запланированные ─────────────────────────────────────────────────────────

@router.message(F.text == "🗓 Запланированные")
async def scheduled_posts(message: Message, db: Database):
    posts = await db.get_scheduled_posts()
    if not posts:
        await message.answer("📭 Нет запланированных публикаций.")
        return

    lines = [f"<b>🗓 Запланированные публикации: {len(posts)}</b>\n"]
    for i, p in enumerate(posts, 1):
        dt = p.get("scheduled_at", "?")
        lines.append(
            f"{i}. {short_post_info(p)}\n"
            f"   📅 {dt}"
        )

    await message.answer("\n".join(lines))

    from aiogram.utils.keyboard import InlineKeyboardBuilder
    builder = InlineKeyboardBuilder()
    for p in posts[:8]:
        name = f"{p['brand']} {p['model']}"
        builder.button(text=f"⚙️ {name}", callback_data=f"viewpost:{p['id']}")
    builder.adjust(1)
    await message.answer("Выберите пост для управления:", reply_markup=builder.as_markup())


# ─── Просмотр конкретного поста ──────────────────────────────────────────────

@router.callback_query(F.data.startswith("viewpost:"))
async def view_post(callback: CallbackQuery, db: Database):
    post_id = int(callback.data.split(":")[1])
    post = await db.get_post(post_id)
    if not post:
        await callback.answer("❌ Пост не найден", show_alert=True)
        return

    name = f"{post['brand']} {post['model']}"
    if post.get("storage"):
        name += f" {post['storage']}"

    status_map = {
        "published": "✅ Опубликован",
        "scheduled": "🗓 Запланирован",
        "cancelled": "❌ Отменён",
        "failed":    "⚠️ Ошибка",
        "pending":   "⏳ Ожидает",
    }
    status_str = status_map.get(post["status"], post["status"])

    lines = [
        f"<b>📄 Пост #{post_id}</b>",
        f"",
        f"📱 {name}",
        f"💰 {post['price']:,} ₽".replace(",", " "),
        f"📊 Статус: {status_str}",
    ]
    if post.get("scheduled_at"):
        lines.append(f"📅 Публикация: {post['scheduled_at'][:16]}")
    if post.get("published_at"):
        lines.append(f"✅ Опубликован: {post['published_at'][:16]}")

    await callback.message.edit_text(
        "\n".join(lines),
        reply_markup=kb_post_actions(post_id, post["status"])
    )
    await callback.answer()


# ─── Действия с постом ────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("pact:"))
async def post_action(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    scheduler: PostScheduler,
    channel_id: str,
):
    parts = callback.data.split(":")
    action = parts[1]

    if action == "back":
        await callback.message.delete()
        await callback.answer()
        return

    post_id = int(parts[2])
    post = await db.get_post(post_id)
    if not post:
        await callback.answer("❌ Пост не найден", show_alert=True)
        return

    if action == "now":
        # Опубликовать немедленно
        await callback.message.edit_text(f"⚡ Публикую пост #{post_id}...")
        await scheduler.publish_now(post_id)
        await callback.message.edit_text(f"✅ Пост #{post_id} опубликован в канале!")
        await callback.answer("Опубликовано!")

    elif action == "cancel":
        await callback.message.edit_text(
            f"❓ Отменить публикацию поста #{post_id}?",
            reply_markup=kb_confirm(
                yes_cb=f"pact_yes:cancel:{post_id}",
                no_cb=f"viewpost:{post_id}"
            )
        )
        await callback.answer()

    elif action == "delete":
        await callback.message.edit_text(
            f"❓ Удалить пост #{post_id} из канала?\n\n"
            f"⚠️ Это действие нельзя отменить.",
            reply_markup=kb_confirm(
                yes_cb=f"pact_yes:delete:{post_id}",
                no_cb=f"viewpost:{post_id}"
            )
        )
        await callback.answer()

    elif action == "reschedule":
        await state.update_data(reschedule_post_id=post_id)
        await state.set_state(RescheduleStates.choosing)
        await callback.message.edit_text(
            f"🗓 Выберите новое время публикации поста #{post_id}:",
            reply_markup=kb_schedule()
        )
        await callback.answer()


@router.callback_query(F.data.startswith("pact_yes:"))
async def post_action_confirm(
    callback: CallbackQuery,
    db: Database,
    scheduler: PostScheduler,
    channel_id: str,
):
    parts = callback.data.split(":")
    action = parts[1]
    post_id = int(parts[2])

    if action == "cancel":
        await scheduler.cancel_job(post_id)
        await callback.message.edit_text(f"❌ Публикация поста #{post_id} отменена.")

    elif action == "delete":
        post = await db.get_post(post_id)
        if post and post.get("channel_msg_id"):
            try:
                from aiogram import Bot
                bot = callback.bot
                await bot.delete_message(channel_id, post["channel_msg_id"])
            except Exception as e:
                logger.warning(f"Не удалось удалить сообщение из канала: {e}")
        await db.delete_post(post_id)
        await callback.message.edit_text(f"🗑 Пост #{post_id} удалён.")

    await callback.answer()


# ─── Перенос публикации ───────────────────────────────────────────────────────

@router.callback_query(RescheduleStates.choosing, F.data.startswith("sched:"))
async def reschedule_choose(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    scheduler: PostScheduler,
):
    action = callback.data.split(":", 1)[1]
    data = await state.get_data()
    post_id = data.get("reschedule_post_id")
    now = datetime.now()

    if action == "back":
        await state.clear()
        await callback.message.edit_text("Перенос отменён.")
        await callback.answer()
        return

    if action == "custom":
        await state.set_state(RescheduleStates.custom_dt)
        await callback.message.edit_text(
            "📅 Введите новую дату и время:\n"
            "<code>ДД.ММ.ГГГГ ЧЧ:ММ</code>"
        )
        await callback.answer()
        return

    times = {
        "now":      now,
        "1h":       now + timedelta(hours=1),
        "3h":       now + timedelta(hours=3),
        "tomorrow": (now + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0),
    }
    new_dt = times.get(action)

    if action == "now":
        await scheduler.publish_now(post_id)
        await state.clear()
        await callback.message.edit_text(f"✅ Пост #{post_id} опубликован!")
    else:
        await scheduler.schedule_post(post_id, new_dt)
        await state.clear()
        await callback.message.edit_text(
            f"✅ Пост #{post_id} перенесён на {new_dt.strftime('%d.%m.%Y %H:%M')}"
        )
    await callback.answer()


@router.message(RescheduleStates.custom_dt)
async def reschedule_custom_dt(message: Message, state: FSMContext, scheduler: PostScheduler):
    text = message.text.strip()
    try:
        new_dt = datetime.strptime(text, "%d.%m.%Y %H:%M")
    except ValueError:
        await message.answer("⚠️ Формат: <code>ДД.ММ.ГГГГ ЧЧ:ММ</code>")
        return

    if new_dt <= datetime.now():
        await message.answer("⚠️ Укажите будущее время.")
        return

    data = await state.get_data()
    post_id = data.get("reschedule_post_id")
    await scheduler.schedule_post(post_id, new_dt)
    await state.clear()
    await message.answer(
        f"✅ Пост #{post_id} перенесён на {new_dt.strftime('%d.%m.%Y %H:%M')}"
    )
