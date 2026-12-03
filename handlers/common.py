"""
Общие обработчики: /start, главное меню, доступ, заявки
"""

import os
import logging
from aiogram import Router, F, Bot
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database import Database
from keyboards import kb_main

logger = logging.getLogger(__name__)
router = Router()

OWNER_ID = int(os.getenv("OWNER_ID", "0"))


async def _notify_admins(bot: Bot, db: Database, user):
    admins = await db.get_admins()
    admin_ids = [a["user_id"] for a in admins]
    if OWNER_ID and OWNER_ID not in admin_ids:
        admin_ids.append(OWNER_ID)

    username = f"@{user.username}" if user.username else "нет username"
    text = (
        f"🔔 <b>Новая заявка на доступ</b>\n\n"
        f"👤 Имя: <b>{user.full_name}</b>\n"
        f"🔗 Username: {username}\n"
        f"🆔 ID: <code>{user.id}</code>\n\n"
        f"Разрешить доступ к боту?"
    )
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Разрешить", callback_data=f"access:allow:{user.id}")
    builder.button(text="❌ Отклонить", callback_data=f"access:deny:{user.id}")
    builder.adjust(2)
    kb = builder.as_markup()

    for aid in admin_ids:
        try:
            await bot.send_message(aid, text, reply_markup=kb)
        except Exception as e:
            logger.warning(f"Не удалось уведомить админа {aid}: {e}")


@router.message(CommandStart())
async def cmd_start(message: Message, db: Database, state: FSMContext, bot: Bot):
    await state.clear()
    user = message.from_user
    await db.upsert_user(user.id, user.username or "", user.full_name)

    # Владелец — всегда доступ
    if user.id == OWNER_ID:
        await db.set_admin(user.id, True)
        await message.answer(
            f"👋 Добро пожаловать, <b>{user.full_name}</b>!\n\n"
            f"🏪 Бот ломбарда <b>«Победа»</b>\n"
            f"Выберите действие:",
            reply_markup=kb_main(is_admin=True)
        )
        return

    # Проверяем разрешён ли доступ
    allowed = await db.is_allowed(user.id)
    if allowed:
        is_admin = await db.is_admin(user.id)
        await message.answer(
            f"👋 Добро пожаловать, <b>{user.full_name}</b>!\n\n"
            f"🏪 Бот ломбарда <b>«Победа»</b>\n"
            f"Выберите действие:",
            reply_markup=kb_main(is_admin)
        )
        return

    # Доступа нет — заявка
    already = await db.has_access_request(user.id)
    if already:
        await message.answer(
            "⏳ <b>Ваша заявка на рассмотрении</b>\n\n"
            "Администратор уже получил уведомление.\n"
            "Как только доступ выдадут — напишите /start снова."
        )
        return

    # Первый раз — создаём заявку
    await db.create_access_request(user.id)
    await _notify_admins(bot, db, user)
    await message.answer(
        "🔒 <b>Доступ закрыт</b>\n\n"
        "Этот бот работает только для сотрудников ломбарда «Победа».\n\n"
        "✅ Заявка отправлена администратору. Ожидайте."
    )


# ── Решение по заявке ─────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("access:"))
async def handle_access(callback: CallbackQuery, db: Database, bot: Bot):
    parts = callback.data.split(":")
    action = parts[1]
    target_id = int(parts[2])

    is_owner = callback.from_user.id == OWNER_ID
    is_adm   = await db.is_admin(callback.from_user.id)
    if not is_owner and not is_adm:
        await callback.answer("🚫 Нет прав", show_alert=True)
        return

    if action == "allow":
        await db.add_allowed_user(target_id, callback.from_user.id)
        await db.resolve_access_request(target_id, "allowed")
        try:
            await bot.send_message(
                target_id,
                "✅ <b>Доступ разрешён!</b>\n\n"
                "Теперь вы можете использовать бота.\n"
                "Нажмите /start"
            )
        except Exception:
            pass
        await callback.message.edit_text(
            callback.message.html_text + "\n\n✅ <b>Доступ выдан</b>"
        )
        await callback.answer("✅ Доступ выдан")

    elif action == "deny":
        await db.resolve_access_request(target_id, "denied")
        try:
            await bot.send_message(
                target_id,
                "❌ <b>В доступе отказано</b>\n\n"
                "Обратитесь к администратору лично."
            )
        except Exception:
            pass
        await callback.message.edit_text(
            callback.message.html_text + "\n\n❌ <b>Отклонено</b>"
        )
        await callback.answer("❌ Отклонено")


# ── Отмена / помощь ───────────────────────────────────────────────────────────

@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext, db: Database):
    await state.clear()
    is_admin = await db.is_admin(message.from_user.id)
    await message.answer("✅ Действие отменено", reply_markup=kb_main(is_admin))


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        "<b>📖 Справка</b>\n\n"
        "/start — главное меню\n"
        "/cancel — отменить действие\n"
        "/channel — подключённый канал\n"
        "/help — эта справка"
    )
