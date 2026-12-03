"""
Управление шаблонами адресов (только для админов)
"""

import logging
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from database import Database
from keyboards import kb_main

logger = logging.getLogger(__name__)
router = Router()


class AddressStates(StatesGroup):
    waiting_title   = State()   # ввод названия
    waiting_address = State()   # ввод адреса
    edit_choose     = State()   # выбор что редактировать
    edit_title      = State()
    edit_address    = State()


# ── Клавиатуры ────────────────────────────────────────────────────────────────

def kb_addresses_list(addresses: list, show_manage: bool = False) -> InlineKeyboardBuilder:
    builder = InlineKeyboardBuilder()
    for a in addresses:
        star = "⭐ " if a["is_default"] else ""
        builder.button(
            text=f"{star}{a['title']}",
            callback_data=f"addr:pick:{a['id']}"
        )
    builder.adjust(1)
    return builder.as_markup()


def kb_addresses_manage(addresses: list) -> InlineKeyboardBuilder:
    builder = InlineKeyboardBuilder()
    for a in addresses:
        star = "⭐ " if a["is_default"] else ""
        builder.button(
            text=f"{star}{a['title']}",
            callback_data=f"addrmgr:view:{a['id']}"
        )
    builder.button(text="➕ Добавить адрес", callback_data="addrmgr:add")
    builder.button(text="◀️ Назад",         callback_data="addrmgr:back")
    builder.adjust(1)
    return builder.as_markup()


def kb_address_actions(addr_id: int, is_default: bool):
    builder = InlineKeyboardBuilder()
    if not is_default:
        builder.button(text="⭐ Сделать основным",  callback_data=f"addrmgr:default:{addr_id}")
    builder.button(text="✏️ Изменить название",    callback_data=f"addrmgr:edittitle:{addr_id}")
    builder.button(text="📝 Изменить адрес",        callback_data=f"addrmgr:editaddr:{addr_id}")
    builder.button(text="🗑 Удалить",               callback_data=f"addrmgr:delete:{addr_id}")
    builder.button(text="◀️ Назад к списку",        callback_data="addrmgr:list")
    builder.adjust(1)
    return builder.as_markup()


# ── Вход в управление адресами ────────────────────────────────────────────────

@router.message(F.text == "📍 Адреса")
async def show_address_manager(message: Message, db: Database):
    if not await db.is_admin(message.from_user.id):
        await message.answer("🚫 Только для администраторов.")
        return
    await _show_address_list(message, db)


async def _show_address_list(target, db: Database, edit: bool = False):
    addresses = await db.get_addresses()
    if not addresses:
        text = (
            "📍 <b>Шаблоны адресов</b>\n\n"
            "Адресов пока нет.\n"
            "Нажмите «➕ Добавить адрес» чтобы создать первый."
        )
    else:
        lines = ["📍 <b>Шаблоны адресов</b>\n"]
        for a in addresses:
            star = "⭐ " if a["is_default"] else "▪️ "
            lines.append(f"{star}<b>{a['title']}</b>\n   {a['address']}")
        text = "\n\n".join(lines)

    builder = InlineKeyboardBuilder()
    for a in addresses:
        star = "⭐ " if a["is_default"] else ""
        builder.button(
            text=f"{star}{a['title']}",
            callback_data=f"addrmgr:view:{a['id']}"
        )
    builder.button(text="➕ Добавить адрес", callback_data="addrmgr:add")
    builder.adjust(1)
    kb = builder.as_markup()

    if edit and hasattr(target, "edit_text"):
        await target.edit_text(text, reply_markup=kb)
    else:
        await target.answer(text, reply_markup=kb)


# ── Колбэки управления ────────────────────────────────────────────────────────

@router.callback_query(F.data.startswith("addrmgr:"))
async def address_manager_cb(callback: CallbackQuery, state: FSMContext, db: Database):
    if not await db.is_admin(callback.from_user.id):
        await callback.answer("🚫 Нет прав", show_alert=True)
        return

    parts = callback.data.split(":")
    action = parts[1]

    if action == "back":
        is_admin = await db.is_admin(callback.from_user.id)
        await callback.message.edit_text("Главное меню:")
        await callback.message.answer("Выберите действие:", reply_markup=kb_main(is_admin))
        await callback.answer()
        return

    if action == "list":
        await _show_address_list(callback.message, db, edit=True)
        await callback.answer()
        return

    if action == "add":
        await state.set_state(AddressStates.waiting_title)
        await callback.message.edit_text(
            "➕ <b>Добавление адреса</b>\n\n"
            "Введите <b>название</b> точки (например: Главный офис, Точка на Ленина):"
        )
        await callback.answer()
        return

    addr_id = int(parts[2])

    if action == "view":
        addr = await db.get_address(addr_id)
        if not addr:
            await callback.answer("Адрес не найден", show_alert=True)
            return
        star = "⭐ Основной\n" if addr["is_default"] else ""
        text = (
            f"📍 <b>{addr['title']}</b>\n\n"
            f"{star}"
            f"<code>{addr['address']}</code>"
        )
        await callback.message.edit_text(
            text,
            reply_markup=kb_address_actions(addr_id, bool(addr["is_default"]))
        )
        await callback.answer()

    elif action == "default":
        await db.set_default_address(addr_id)
        await _show_address_list(callback.message, db, edit=True)
        await callback.answer("⭐ Основной адрес обновлён")

    elif action == "delete":
        await db.delete_address(addr_id)
        await _show_address_list(callback.message, db, edit=True)
        await callback.answer("🗑 Адрес удалён")

    elif action == "edittitle":
        await state.update_data(edit_addr_id=addr_id)
        await state.set_state(AddressStates.edit_title)
        await callback.message.edit_text(
            "✏️ Введите новое <b>название</b> адреса:"
        )
        await callback.answer()

    elif action == "editaddr":
        await state.update_data(edit_addr_id=addr_id)
        await state.set_state(AddressStates.edit_address)
        await callback.message.edit_text(
            "📝 Введите новый <b>адрес</b>:"
        )
        await callback.answer()


# ── FSM: добавление нового адреса ─────────────────────────────────────────────

@router.message(AddressStates.waiting_title)
async def addr_got_title(message: Message, state: FSMContext):
    title = message.text.strip()
    if len(title) < 2:
        await message.answer("⚠️ Слишком короткое название. Введите ещё раз:")
        return
    await state.update_data(new_title=title)
    await state.set_state(AddressStates.waiting_address)
    await message.answer(
        f"✅ Название: <b>{title}</b>\n\n"
        f"Теперь введите сам <b>адрес</b>:\n"
        f"Пример: <code>ул. Победы, д. 5, г. Москва</code>"
    )


@router.message(AddressStates.waiting_address)
async def addr_got_address(message: Message, state: FSMContext, db: Database):
    address = message.text.strip()
    if len(address) < 5:
        await message.answer("⚠️ Слишком короткий адрес. Введите полный адрес:")
        return

    data = await state.get_data()
    title = data["new_title"]

    addr_id = await db.add_address(title, address)

    # Если это первый адрес — делаем его основным
    all_addrs = await db.get_addresses()
    if len(all_addrs) == 1:
        await db.set_default_address(addr_id)

    await state.clear()
    is_admin = await db.is_admin(message.from_user.id)

    addresses = await db.get_addresses()
    lines = ["✅ <b>Адрес добавлен!</b>\n\n📍 <b>Все адреса:</b>\n"]
    for a in addresses:
        star = "⭐ " if a["is_default"] else "▪️ "
        lines.append(f"{star}<b>{a['title']}</b>\n   {a['address']}")

    builder = InlineKeyboardBuilder()
    for a in addresses:
        star = "⭐ " if a["is_default"] else ""
        builder.button(
            text=f"{star}{a['title']}",
            callback_data=f"addrmgr:view:{a['id']}"
        )
    builder.button(text="➕ Добавить ещё", callback_data="addrmgr:add")
    builder.adjust(1)

    await message.answer("\n\n".join(lines), reply_markup=builder.as_markup())


# ── FSM: редактирование адреса ────────────────────────────────────────────────

@router.message(AddressStates.edit_title)
async def addr_edit_title(message: Message, state: FSMContext, db: Database):
    title = message.text.strip()
    if len(title) < 2:
        await message.answer("⚠️ Слишком короткое. Введите ещё раз:")
        return
    data = await state.get_data()
    addr = await db.get_address(data["edit_addr_id"])
    await db.update_address(data["edit_addr_id"], title, addr["address"])
    await state.clear()
    await message.answer(f"✅ Название изменено на: <b>{title}</b>")
    await _show_address_list(message, db)


@router.message(AddressStates.edit_address)
async def addr_edit_address(message: Message, state: FSMContext, db: Database):
    address = message.text.strip()
    if len(address) < 5:
        await message.answer("⚠️ Слишком короткий. Введите полный адрес:")
        return
    data = await state.get_data()
    addr = await db.get_address(data["edit_addr_id"])
    await db.update_address(data["edit_addr_id"], addr["title"], address)
    await state.clear()
    await message.answer(f"✅ Адрес изменён на:\n<code>{address}</code>")
    await _show_address_list(message, db)


# ── Выбор адреса при создании поста (вызывается из new_post) ─────────────────

async def show_address_picker(target, db: Database, edit: bool = False):
    """Показать кнопки выбора адреса при создании объявления"""
    addresses = await db.get_addresses()

    builder = InlineKeyboardBuilder()
    for a in addresses:
        star = "⭐ " if a["is_default"] else ""
        builder.button(
            text=f"{star}{a['title']}",
            callback_data=f"addr:pick:{a['id']}"
        )
    builder.button(text="✏️ Ввести вручную", callback_data="addr:manual")
    builder.adjust(1)
    kb = builder.as_markup()

    text = "📍 <b>Шаг 9: Адрес</b>\n\nВыберите адрес ломбарда:"

    if not addresses:
        # Нет сохранённых — сразу ручной ввод
        if edit and hasattr(target, "edit_text"):
            await target.edit_text(
                "📍 <b>Шаг 9: Адрес</b>\n\n"
                "Введите адрес ломбарда для объявления:\n"
                "Пример: <code>ул. Победы, д. 5</code>"
            )
        else:
            await target.answer(
                "📍 <b>Шаг 9: Адрес</b>\n\n"
                "Введите адрес ломбарда для объявления:\n"
                "Пример: <code>ул. Победы, д. 5</code>"
            )
        return False  # нет адресов — ручной ввод
    else:
        if edit and hasattr(target, "edit_text"):
            await target.edit_text(text, reply_markup=kb)
        else:
            await target.answer(text, reply_markup=kb)
        return True  # есть адреса
