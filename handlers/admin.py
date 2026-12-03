"""
Админ-панель
"""

import logging
import os
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from database import Database
from keyboards import kb_admin, kb_main
from states import AdminStates
from formatter import short_post_info

logger = logging.getLogger(__name__)
router = Router()

OWNER_ID = int(os.getenv("OWNER_ID", "0"))


async def _is_admin(user_id: int, db: Database) -> bool:
    if user_id == OWNER_ID:
        return True
    return await db.is_admin(user_id)


# ─── Вход в панель ────────────────────────────────────────────────────────────

@router.message(F.text == "⚙️ Админ-панель")
async def admin_panel(message: Message, db: Database):
    if not await _is_admin(message.from_user.id, db):
        await message.answer("🚫 Доступ запрещён.")
        return
    await message.answer(
        "<b>⚙️ Админ-панель ломбарда «Победа»</b>",
        reply_markup=kb_admin()
    )


@router.callback_query(F.data.startswith("adm:"))
async def admin_actions(callback: CallbackQuery, state: FSMContext, db: Database):
    if not await _is_admin(callback.from_user.id, db):
        await callback.answer("🚫 Нет доступа", show_alert=True)
        return

    action = callback.data.split(":", 1)[1]

    if action == "stats":
        st = await db.stats()
        text = (
            "<b>📊 Статистика</b>\n\n"
            f"👥 Пользователей: {st['users']}\n"
            f"✅ Опубликовано: {st['published']}\n"
            f"🗓 Запланировано: {st['scheduled']}\n"
            f"❌ Отменено: {st['cancelled']}"
        )
        await callback.message.edit_text(text, reply_markup=_kb_back_admin())

    elif action == "users":
        users = await db.get_all_users()
        lines = [f"<b>👥 Сотрудники ({len(users)})</b>\n"]
        for u in users:
            role = "👑 Админ" if u["is_admin"] else "👤 Сотрудник"
            status = "✅" if u["is_active"] else "🚫"
            name = u.get("full_name") or u.get("username") or str(u["user_id"])
            lines.append(f"{status} {role}: {name} (ID: {u['user_id']})")
        await callback.message.edit_text(
            "\n".join(lines) or "Пусто",
            reply_markup=_kb_back_admin()
        )

    elif action == "adduser":
        await state.set_state(AdminStates.add_user)
        await callback.message.edit_text(
            "➕ <b>Добавить сотрудника</b>\n\n"
            "Введите юзернейм или ID:\n\n"
            "• <code>@username</code> — если сотрудник уже писал боту\n"
            "• <code>123456789</code> — числовой ID (узнать через @userinfobot)\n\n"
            "Введите:"
        )

    elif action == "deluser":
        await state.set_state(AdminStates.del_user)
        await callback.message.edit_text(
            "➖ <b>Удалить сотрудника</b>\n\n"
            "Введите Telegram ID сотрудника для удаления:"
        )

    elif action == "allposts":
        posts = await db.get_all_posts("published")
        if not posts:
            await callback.message.edit_text(
                "Нет опубликованных постов.",
                reply_markup=_kb_back_admin()
            )
            return
        lines = [f"<b>📋 Все публикации ({len(posts)})</b>\n"]
        for i, p in enumerate(posts[:20], 1):
            dt = (p.get("published_at") or "")[:16]
            lines.append(f"{i}. {short_post_info(p)} | {dt}")
        await callback.message.edit_text(
            "\n".join(lines),
            reply_markup=_kb_back_admin()
        )

    elif action == "scheduled":
        posts = await db.get_all_posts("scheduled")
        if not posts:
            await callback.message.edit_text(
                "Нет запланированных постов.",
                reply_markup=_kb_back_admin()
            )
            return
        lines = [f"<b>🗓 Запланированные ({len(posts)})</b>\n"]
        for i, p in enumerate(posts, 1):
            dt = (p.get("scheduled_at") or "")[:16]
            lines.append(f"{i}. {short_post_info(p)} | {dt}")
        await callback.message.edit_text(
            "\n".join(lines),
            reply_markup=_kb_back_admin()
        )

    await callback.answer()


@router.callback_query(F.data == "adm:back")
async def admin_back(callback: CallbackQuery):
    await callback.message.edit_text(
        "<b>⚙️ Админ-панель ломбарда «Победа»</b>",
        reply_markup=kb_admin()
    )
    await callback.answer()


# ─── Добавить сотрудника ──────────────────────────────────────────────────────

@router.message(AdminStates.add_user)
async def admin_add_user(message: Message, state: FSMContext, db: Database):
    text = message.text.strip().lstrip("@")

    # Если ввели @username или просто username
    if not text.lstrip("-").isdigit():
        # Ищем по юзернейму в БД (пользователь должен был написать боту хоть раз)
        username = text
        user = await db.get_user_by_username(username)
        if not user:
            await message.answer(
                f"⚠️ Пользователь @{username} не найден в базе.\n\n"
                f"Попросите сотрудника сначала написать боту /start,\n"
                f"после этого его можно будет добавить по юзернейму.\n\n"
                f"Или введите числовой ID (узнать через @userinfobot)."
            )
            return
        user_id = user["user_id"]
        name = user.get("full_name") or f"@{username}"
    else:
        user_id = int(text)
        name = str(user_id)

    await db.add_allowed_user(user_id, message.from_user.id)
    await state.clear()

    is_admin = await db.is_admin(message.from_user.id)
    await message.answer(
        f"✅ Сотрудник добавлен!\n\n"
        f"👤 {name}\n"
        f"🆔 ID: {user_id}\n\n"
        f"Теперь он может использовать бота.",
        reply_markup=kb_main(is_admin)
    )


# ─── Удалить сотрудника ───────────────────────────────────────────────────────

@router.message(AdminStates.del_user)
async def admin_del_user(message: Message, state: FSMContext, db: Database):
    text = message.text.strip().lstrip("@")

    if not text.lstrip("-").isdigit():
        user = await db.get_user_by_username(text)
        if not user:
            await message.answer(f"⚠️ Пользователь @{text} не найден.")
            return
        user_id = user["user_id"]
        name = user.get("full_name") or f"@{text}"
    else:
        user_id = int(text)
        name = str(user_id)

    if user_id == OWNER_ID:
        await message.answer("⚠️ Нельзя удалить владельца бота.")
        return

    await db.remove_allowed_user(user_id)
    await state.clear()

    is_admin = await db.is_admin(message.from_user.id)
    await message.answer(
        f"✅ Сотрудник удалён: {name}",
        reply_markup=kb_main(is_admin)
    )


def _kb_back_admin():
    from aiogram.utils.keyboard import InlineKeyboardBuilder
    builder = InlineKeyboardBuilder()
    builder.button(text="◀️ Назад", callback_data="adm:back")
    return builder.as_markup()
