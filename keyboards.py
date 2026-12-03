"""
Клавиатуры (inline и reply)
"""

from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from catalog import (
    CATEGORIES, BRANDS, MODELS, STORAGE_OPTIONS,
    CONDITIONS, KIT_ITEMS,
)


def kb_remove():
    return ReplyKeyboardRemove()


# ── Главное меню ───────────────────────────────────────────────────────────

def kb_main(is_admin: bool = False) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.button(text="📦 Новое объявление")
    builder.button(text="📋 Мои объявления")
    builder.button(text="🗓 Запланированные")
    if is_admin:
        builder.button(text="📍 Адреса")
        builder.button(text="⚙️ Админ-панель")
    builder.adjust(2)
    return builder.as_markup(resize_keyboard=True)


# ── Шаг 1: категория ──────────────────────────────────────────────────────

def kb_categories() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for key, label in CATEGORIES.items():
        builder.button(text=label, callback_data=f"cat:{key}")
    builder.button(text="❌ Отмена", callback_data="cancel")
    builder.adjust(2, 2, 2, 1)
    return builder.as_markup()


# ── Шаг 2: бренд ─────────────────────────────────────────────────────────

def kb_brands(category: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for brand in BRANDS.get(category, []):
        builder.button(text=brand, callback_data=f"brand:{brand}")
    builder.button(text="◀️ Назад", callback_data="back:category")
    builder.adjust(3)
    return builder.as_markup()


# ── Шаг 3: модель ────────────────────────────────────────────────────────

def kb_models(category: str, brand: str) -> InlineKeyboardMarkup:
    key = f"{brand}_{category}"
    models = MODELS.get(key, [])
    builder = InlineKeyboardBuilder()
    for m in models:
        builder.button(text=m, callback_data=f"model:{m}")
    builder.button(text="✏️ Ввести вручную", callback_data="model:__manual__")
    builder.button(text="◀️ Назад", callback_data="back:brand")
    builder.adjust(1)
    return builder.as_markup()


# ── Шаг 4: память ─────────────────────────────────────────────────────────

def kb_storage() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for s in STORAGE_OPTIONS:
        builder.button(text=s, callback_data=f"storage:{s}")
    builder.button(text="⏭ Пропустить", callback_data="storage:__skip__")
    builder.button(text="◀️ Назад", callback_data="back:model")
    builder.adjust(3, 3, 1, 1)
    return builder.as_markup()


# ── Шаг 5: состояние ─────────────────────────────────────────────────────

def kb_conditions() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for key, label in CONDITIONS.items():
        builder.button(text=label, callback_data=f"cond:{key}")
    builder.button(text="◀️ Назад", callback_data="back:storage")
    builder.adjust(2, 2, 1, 1)
    return builder.as_markup()


# ── Шаг 6: комплектность ─────────────────────────────────────────────────

def kb_kit(selected: list) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for item in KIT_ITEMS:
        check = "✅ " if item in selected else ""
        builder.button(text=f"{check}{item}", callback_data=f"kit:{item}")
    builder.button(text="✔️ Готово", callback_data="kit:__done__")
    builder.button(text="◀️ Назад", callback_data="back:condition")
    builder.adjust(2)
    return builder.as_markup()


# ── Предпросмотр ──────────────────────────────────────────────────────────

def kb_preview() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Опубликовать", callback_data="preview:confirm")
    builder.button(text="✏️ Изменить",    callback_data="preview:edit")
    builder.button(text="❌ Отменить",    callback_data="preview:cancel")
    builder.adjust(1)
    return builder.as_markup()


# ── Расписание ────────────────────────────────────────────────────────────

def kb_schedule() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="⚡ Сейчас",        callback_data="sched:now")
    builder.button(text="⏰ Через 1 час",   callback_data="sched:1h")
    builder.button(text="⏰ Через 3 часа",  callback_data="sched:3h")
    builder.button(text="📅 Завтра",        callback_data="sched:tomorrow")
    builder.button(text="🗓 Выбрать дату",  callback_data="sched:custom")
    builder.button(text="◀️ Назад",         callback_data="sched:back")
    builder.adjust(1)
    return builder.as_markup()


# ── Список постов ─────────────────────────────────────────────────────────

def kb_post_actions(post_id: int, status: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    if status == "scheduled":
        builder.button(text="⚡ Опубликовать сейчас", callback_data=f"pact:now:{post_id}")
        builder.button(text="🗓 Перенести",           callback_data=f"pact:reschedule:{post_id}")
        builder.button(text="❌ Отменить",            callback_data=f"pact:cancel:{post_id}")
    elif status == "published":
        builder.button(text="🗑 Удалить из канала",   callback_data=f"pact:delete:{post_id}")
    builder.button(text="◀️ Назад", callback_data="pact:back")
    builder.adjust(1)
    return builder.as_markup()


# ── Редактирование поля ───────────────────────────────────────────────────

def kb_edit_fields() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    fields = [
        ("📱 Категория",       "edit:category"),
        ("🏷 Бренд",           "edit:brand"),
        ("📝 Модель",          "edit:model"),
        ("💾 Память",          "edit:storage"),
        ("⭐ Состояние",       "edit:condition"),
        ("📦 Комплект",        "edit:kit"),
        ("💰 Цена",            "edit:price"),
        ("🖼 Фото",            "edit:photos"),
    ]
    for label, cb in fields:
        builder.button(text=label, callback_data=cb)
    builder.button(text="◀️ Назад к предпросмотру", callback_data="edit:back")
    builder.adjust(2)
    return builder.as_markup()


# ── Подтверждение отмены ──────────────────────────────────────────────────

def kb_confirm(yes_cb: str, no_cb: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="✅ Да", callback_data=yes_cb)
    builder.button(text="❌ Нет", callback_data=no_cb)
    builder.adjust(2)
    return builder.as_markup()


# ── Админ-панель ──────────────────────────────────────────────────────────

def kb_admin() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="📊 Статистика",          callback_data="adm:stats")
    builder.button(text="👥 Сотрудники",          callback_data="adm:users")
    builder.button(text="➕ Добавить сотрудника", callback_data="adm:adduser")
    builder.button(text="➖ Удалить сотрудника",  callback_data="adm:deluser")
    builder.button(text="📋 Все публикации",       callback_data="adm:allposts")
    builder.button(text="🗑 Запланированные",      callback_data="adm:scheduled")
    builder.adjust(2)
    return builder.as_markup()
