"""
Создание нового объявления — все шаги FSM
"""

import logging
import os
from datetime import datetime, timedelta

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, InputMediaPhoto

from database import Database
from formatter import build_caption, build_preview
from keyboards import (
    kb_categories, kb_brands, kb_models, kb_storage,
    kb_conditions, kb_kit, kb_preview, kb_schedule, kb_main,
)
from scheduler import PostScheduler
from states import NewPost
from catalog import MODELS, CONDITION_LABELS

logger = logging.getLogger(__name__)
router = Router()

OWNER_ID = int(os.getenv("OWNER_ID", "0"))


# ─────────────────────────────────────────────────────────────────────────────
# Утилиты
# ─────────────────────────────────────────────────────────────────────────────

async def _require_access(event, db: Database) -> bool:
    user_id = event.from_user.id
    if user_id == OWNER_ID:
        return True
    allowed = await db.is_allowed(user_id)
    if not allowed:
        text = "🚫 Доступ закрыт. Обратитесь к администратору."
        if hasattr(event, "answer"):
            await event.answer(text)
        else:
            await event.message.answer(text)
    return allowed


async def _send_preview(message: Message, data: dict):
    """Отправить предпросмотр с фото"""
    photos = data.get("photos", [])
    text = build_preview(data)

    if not photos:
        await message.answer(text, reply_markup=kb_preview())
        return

    if len(photos) == 1:
        await message.answer_photo(
            photo=photos[0],
            caption=text,
            reply_markup=kb_preview(),
        )
    else:
        media = [
            InputMediaPhoto(media=p, caption=text if i == 0 else None)
            for i, p in enumerate(photos)
        ]
        await message.answer_media_group(media=media)
        await message.answer("Выберите действие:", reply_markup=kb_preview())


def _kb_reply(*buttons):
    from aiogram.utils.keyboard import ReplyKeyboardBuilder
    builder = ReplyKeyboardBuilder()
    for b in buttons:
        builder.button(text=b)
    builder.adjust(len(buttons))
    return builder.as_markup(resize_keyboard=True, one_time_keyboard=True)


# ─────────────────────────────────────────────────────────────────────────────
# Шаг 0: старт — ожидание фото
# ─────────────────────────────────────────────────────────────────────────────

@router.message(F.text == "📦 Новое объявление")
async def new_post_start(message: Message, state: FSMContext, db: Database):
    if not await _require_access(message, db):
        return
    await state.clear()
    await state.set_state(NewPost.photos)
    await state.update_data(photos=[], media_group_ids=[])
    await message.answer(
        "📸 <b>Шаг 1: Фотографии</b>\n\n"
        "Отправьте одну или несколько фотографий товара (до 10 шт).\n"
        "Когда все фото загружены — нажмите кнопку.",
        reply_markup=_kb_reply("✅ Фото загружены", "❌ Отмена")
    )


@router.message(NewPost.photos, F.photo)
async def collect_photo(message: Message, state: FSMContext):
    data = await state.get_data()
    photos = data.get("photos", [])
    mg_ids = data.get("media_group_ids", [])

    file_id = message.photo[-1].file_id
    mg_id = message.media_group_id

    if mg_id:
        if mg_id not in mg_ids:
            mg_ids.append(mg_id)
        if len(photos) < 10:
            photos.append(file_id)
    else:
        if len(photos) < 10:
            photos.append(file_id)
        else:
            await message.answer("⚠️ Максимум 10 фото. Нажмите «✅ Фото загружены».")
            return

    await state.update_data(photos=photos, media_group_ids=mg_ids)
    if len(photos) == 1:
        await message.answer("✅ Фото принято. Добавьте ещё или нажмите «✅ Фото загружены».")
    else:
        await message.answer(f"✅ Фото {len(photos)}/10. Добавьте ещё или нажмите «✅ Фото загружены».")


@router.message(NewPost.photos, F.text == "✅ Фото загружены")
async def photos_done(message: Message, state: FSMContext):
    data = await state.get_data()
    if not data.get("photos"):
        await message.answer("⚠️ Сначала отправьте хотя бы одно фото!")
        return
    await state.set_state(NewPost.category)
    await message.answer(
        f"📱 <b>Шаг 2: Категория</b>\n\n"
        f"Загружено фото: {len(data['photos'])}\n\n"
        f"Выберите категорию товара:",
        reply_markup=kb_categories(),
    )


@router.message(NewPost.photos, F.text == "❌ Отмена")
async def photos_cancel(message: Message, state: FSMContext, db: Database):
    await state.clear()
    is_admin = await db.is_admin(message.from_user.id)
    await message.answer("❌ Отменено.", reply_markup=kb_main(is_admin))


@router.message(NewPost.photos)
async def photos_wrong(message: Message):
    await message.answer("📸 Отправьте фото или нажмите «✅ Фото загружены».")


# ─────────────────────────────────────────────────────────────────────────────
# Шаг 2: категория
# ─────────────────────────────────────────────────────────────────────────────

@router.callback_query(NewPost.category, F.data.startswith("cat:"))
async def choose_category(callback: CallbackQuery, state: FSMContext):
    category = callback.data.split(":", 1)[1]
    await state.update_data(category=category)
    await state.set_state(NewPost.brand)
    await callback.message.edit_text(
        "🏷 <b>Шаг 3: Производитель</b>\n\nВыберите бренд:",
        reply_markup=kb_brands(category),
    )
    await callback.answer()


@router.callback_query(NewPost.category, F.data == "cancel")
async def cancel_from_category(callback: CallbackQuery, state: FSMContext, db: Database):
    await state.clear()
    is_admin = await db.is_admin(callback.from_user.id)
    await callback.message.edit_text("❌ Создание объявления отменено.")
    await callback.message.answer("Главное меню:", reply_markup=kb_main(is_admin))
    await callback.answer()


# ─────────────────────────────────────────────────────────────────────────────
# Шаг 3: бренд
# ─────────────────────────────────────────────────────────────────────────────

@router.callback_query(NewPost.brand, F.data.startswith("brand:"))
async def choose_brand(callback: CallbackQuery, state: FSMContext):
    brand = callback.data.split(":", 1)[1]
    await state.update_data(brand=brand)
    data = await state.get_data()
    category = data["category"]

    key = f"{brand}_{category}"
    models = MODELS.get(key, [])

    if not models:
        # Нет моделей — сразу ручной ввод
        await state.set_state(NewPost.model_text)
        await callback.message.edit_text(
            "📝 <b>Шаг 4: Модель</b>\n\n"
            "Введите полное название устройства:\n"
            "Пример: <code>Samsung Galaxy A54 5G</code>"
        )
    else:
        await state.set_state(NewPost.model)
        await callback.message.edit_text(
            f"📝 <b>Шаг 4: Модель</b>\n\n"
            f"Выберите модель <b>{brand}</b>:",
            reply_markup=kb_models(category, brand),
        )
    await callback.answer()


@router.callback_query(NewPost.brand, F.data == "back:category")
async def back_brand_to_category(callback: CallbackQuery, state: FSMContext):
    await state.set_state(NewPost.category)
    await callback.message.edit_text(
        "📱 <b>Шаг 2: Категория</b>\n\nВыберите категорию товара:",
        reply_markup=kb_categories(),
    )
    await callback.answer()


# ─────────────────────────────────────────────────────────────────────────────
# Шаг 4: модель
# ─────────────────────────────────────────────────────────────────────────────

@router.callback_query(NewPost.model, F.data.startswith("model:"))
async def choose_model(callback: CallbackQuery, state: FSMContext):
    model = callback.data.split(":", 1)[1]
    if model == "__manual__":
        await state.set_state(NewPost.model_text)
        await callback.message.edit_text(
            "📝 Введите название модели вручную:"
        )
        await callback.answer()
        return
    await state.update_data(model=model)
    await _go_to_storage(callback.message, state, edit=True)
    await callback.answer()


@router.message(NewPost.model_text)
async def model_manual(message: Message, state: FSMContext):
    model = message.text.strip()
    if len(model) < 2:
        await message.answer("⚠️ Слишком короткое. Введите ещё раз:")
        return
    await state.update_data(model=model)
    await _go_to_storage(message, state, edit=False)


@router.callback_query(NewPost.model, F.data == "back:brand")
async def back_model_to_brand(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await state.set_state(NewPost.brand)
    await callback.message.edit_text(
        "🏷 <b>Шаг 3: Производитель</b>\n\nВыберите бренд:",
        reply_markup=kb_brands(data["category"]),
    )
    await callback.answer()


async def _go_to_storage(target, state: FSMContext, edit: bool = False):
    await state.set_state(NewPost.storage)
    text = "💾 <b>Шаг 5: Объём памяти</b>\n\nВыберите объём памяти или пропустите:"
    if edit:
        await target.edit_text(text, reply_markup=kb_storage())
    else:
        await target.answer(text, reply_markup=kb_storage())


# ─────────────────────────────────────────────────────────────────────────────
# Шаг 5: память
# ─────────────────────────────────────────────────────────────────────────────

@router.callback_query(NewPost.storage, F.data.startswith("storage:"))
async def choose_storage(callback: CallbackQuery, state: FSMContext):
    storage = callback.data.split(":", 1)[1]
    if storage == "__skip__":
        storage = None
    await state.update_data(storage=storage)

    data = await state.get_data()
    if data.get("brand") == "Apple" and data.get("category") == "phone":
        await state.set_state(NewPost.battery)
        await callback.message.edit_text(
            "🔋 <b>Шаг 5б: Состояние АКБ</b>\n\n"
            "Введите процент ёмкости аккумулятора.\n"
            "Настройки → Аккумулятор → Состояние аккумулятора\n\n"
            "Пример: <code>87</code>"
        )
    else:
        await state.set_state(NewPost.condition)
        await callback.message.edit_text(
            "⭐ <b>Шаг 6: Состояние</b>\n\nОцените состояние товара:",
            reply_markup=kb_conditions(),
        )
    await callback.answer()


@router.callback_query(NewPost.storage, F.data == "back:model")
async def back_storage_to_model(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    key = f"{data.get('brand')}_{data.get('category')}"
    models = MODELS.get(key, [])

    if not models:
        # У этого бренда нет списка — назад к ручному вводу
        await state.set_state(NewPost.model_text)
        await callback.message.edit_text(
            "📝 <b>Шаг 4: Модель</b>\n\nВведите название устройства вручную:"
        )
    else:
        await state.set_state(NewPost.model)
        await callback.message.edit_text(
            f"📝 <b>Шаг 4: Модель</b>\n\nВыберите модель <b>{data.get('brand')}</b>:",
            reply_markup=kb_models(data["category"], data["brand"]),
        )
    await callback.answer()


# ─────────────────────────────────────────────────────────────────────────────
# Шаг 5б: АКБ (только iPhone)
# ─────────────────────────────────────────────────────────────────────────────

@router.message(NewPost.battery)
async def enter_battery(message: Message, state: FSMContext):
    text = message.text.strip().replace("%", "")
    if not text.isdigit():
        await message.answer("⚠️ Введите только число, например: <code>87</code>")
        return
    pct = int(text)
    if pct < 1 or pct > 100:
        await message.answer("⚠️ Укажите процент от 1 до 100.")
        return
    await state.update_data(battery=pct)
    await state.set_state(NewPost.condition)
    await message.answer(
        "⭐ <b>Шаг 6: Состояние</b>\n\nОцените состояние товара:",
        reply_markup=kb_conditions(),
    )


# ─────────────────────────────────────────────────────────────────────────────
# Шаг 6: состояние
# ─────────────────────────────────────────────────────────────────────────────

@router.callback_query(NewPost.condition, F.data.startswith("cond:"))
async def choose_condition(callback: CallbackQuery, state: FSMContext):
    cond = callback.data.split(":", 1)[1]
    if cond == "custom":
        await state.set_state(NewPost.cond_text)
        await callback.message.edit_text("✏️ Опишите состояние товара своими словами:")
        await callback.answer()
        return
    await state.update_data(condition=cond)
    await _go_to_kit(callback.message, state, edit=True)
    await callback.answer()


@router.message(NewPost.cond_text)
async def condition_custom(message: Message, state: FSMContext):
    text = message.text.strip()
    if len(text) < 3:
        await message.answer("⚠️ Слишком короткое. Введите ещё раз:")
        return
    await state.update_data(condition=text)
    await _go_to_kit(message, state, edit=False)


@router.callback_query(NewPost.condition, F.data == "back:storage")
async def back_condition_to_storage(callback: CallbackQuery, state: FSMContext):
    await state.set_state(NewPost.storage)
    await callback.message.edit_text(
        "💾 <b>Шаг 5: Объём памяти</b>\n\nВыберите объём памяти или пропустите:",
        reply_markup=kb_storage(),
    )
    await callback.answer()


async def _go_to_kit(target, state: FSMContext, edit: bool = False):
    await state.update_data(kit=[])
    await state.set_state(NewPost.kit)
    text = (
        "📦 <b>Шаг 7: Комплектность</b>\n\n"
        "Выберите что входит в комплект (можно несколько).\n"
        "Нажмите <b>«✔️ Готово»</b> когда выбрали всё."
    )
    if edit:
        await target.edit_text(text, reply_markup=kb_kit([]))
    else:
        await target.answer(text, reply_markup=kb_kit([]))


# ─────────────────────────────────────────────────────────────────────────────
# Шаг 7: комплектность
# ─────────────────────────────────────────────────────────────────────────────

@router.callback_query(NewPost.kit, F.data.startswith("kit:"))
async def choose_kit(callback: CallbackQuery, state: FSMContext):
    item = callback.data.split(":", 1)[1]
    data = await state.get_data()
    kit = data.get("kit", [])

    if item == "__done__":
        if not kit:
            await callback.answer("⚠️ Выберите хотя бы один пункт!", show_alert=True)
            return
        await _go_to_price(callback.message, state, edit=True)
        await callback.answer()
        return

    if item in kit:
        kit.remove(item)
    else:
        kit.append(item)

    await state.update_data(kit=kit)
    await callback.message.edit_reply_markup(reply_markup=kb_kit(kit))
    await callback.answer()


@router.callback_query(NewPost.kit, F.data == "back:condition")
async def back_kit_to_condition(callback: CallbackQuery, state: FSMContext):
    await state.set_state(NewPost.condition)
    await callback.message.edit_text(
        "⭐ <b>Шаг 6: Состояние</b>\n\nОцените состояние товара:",
        reply_markup=kb_conditions(),
    )
    await callback.answer()


async def _go_to_price(target, state: FSMContext, edit: bool = False):
    await state.set_state(NewPost.price)
    text = (
        "💰 <b>Шаг 8: Цена</b>\n\n"
        "Введите цену в рублях (только цифры):\n"
        "Пример: <code>25000</code>"
    )
    if edit:
        await target.edit_text(text)
    else:
        await target.answer(text)


# ─────────────────────────────────────────────────────────────────────────────
# Шаг 8: цена
# ─────────────────────────────────────────────────────────────────────────────

@router.message(NewPost.price)
async def enter_price(message: Message, state: FSMContext, db: Database):
    text = message.text.strip().replace(" ", "").replace(",", "").replace(".", "")
    if not text.isdigit():
        await message.answer(
            "⚠️ Введите цену только цифрами.\n"
            "Пример: <code>25000</code>"
        )
        return
    price = int(text)
    if price <= 0 or price > 10_000_000:
        await message.answer("⚠️ Укажите реальную цену от 1 до 10 000 000 рублей.")
        return

    await state.update_data(price=price)
    await state.set_state(NewPost.address)

    from handlers.addresses import show_address_picker
    await show_address_picker(message, db, edit=False)


# ─────────────────────────────────────────────────────────────────────────────
# Шаг 9: адрес — выбор из списка или ручной ввод
# ─────────────────────────────────────────────────────────────────────────────

@router.callback_query(NewPost.address, F.data.startswith("addr:"))
async def address_pick_cb(callback: CallbackQuery, state: FSMContext, db: Database):
    parts = callback.data.split(":")
    action = parts[1]

    if action == "manual":
        await state.update_data(address_manual=True)
        await callback.message.edit_text(
            "📍 Введите адрес вручную:\n"
            "Пример: <code>ул. Победы, д. 5, г. Москва</code>"
        )
        await callback.answer()
        return

    if action == "pick":
        addr_id = int(parts[2])
        addr = await db.get_address(addr_id)
        if not addr:
            await callback.answer("Адрес не найден", show_alert=True)
            return

        await state.update_data(address=addr["address"], address_manual=False)
        data = await state.get_data()
        await state.set_state(NewPost.preview)

        is_admin = await db.is_admin(callback.from_user.id)
        await callback.message.edit_text(f"✅ Адрес выбран: <b>{addr['title']}</b>")
        await callback.message.answer("🔍 Готовлю предпросмотр...", reply_markup=kb_main(is_admin))
        await _send_preview(callback.message, data)
        await callback.answer()


@router.message(NewPost.address)
async def enter_address_manual(message: Message, state: FSMContext, db: Database):
    text = message.text.strip()
    if len(text) < 5:
        await message.answer(
            "⚠️ Адрес слишком короткий.\n"
            "Пример: <code>ул. Победы, д. 5, г. Москва</code>"
        )
        return

    await state.update_data(address=text)
    data = await state.get_data()
    await state.set_state(NewPost.preview)

    is_admin = await db.is_admin(message.from_user.id)
    await message.answer("🔍 Готовлю предпросмотр...", reply_markup=kb_main(is_admin))
    await _send_preview(message, data)


# ─────────────────────────────────────────────────────────────────────────────
# Предпросмотр
# ─────────────────────────────────────────────────────────────────────────────

@router.callback_query(NewPost.preview, F.data == "preview:confirm")
async def preview_confirm(callback: CallbackQuery, state: FSMContext):
    await state.set_state(NewPost.schedule)
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(
        "🗓 <b>Когда опубликовать?</b>",
        reply_markup=kb_schedule(),
    )
    await callback.answer()


@router.callback_query(NewPost.preview, F.data == "preview:edit")
async def preview_edit(callback: CallbackQuery, state: FSMContext):
    # Возвращаем на категорию — начать заново проще и надёжнее
    await state.set_state(NewPost.category)
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(
        "✏️ Начнём заново. Выберите категорию:",
        reply_markup=kb_categories(),
    )
    await callback.answer()


@router.callback_query(NewPost.preview, F.data == "preview:cancel")
async def preview_cancel(callback: CallbackQuery, state: FSMContext, db: Database):
    await state.clear()
    is_admin = await db.is_admin(callback.from_user.id)
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer("❌ Создание отменено.", reply_markup=kb_main(is_admin))
    await callback.answer()


# ─────────────────────────────────────────────────────────────────────────────
# Расписание
# ─────────────────────────────────────────────────────────────────────────────

@router.callback_query(NewPost.schedule, F.data.startswith("sched:"))
async def choose_schedule(
    callback: CallbackQuery,
    state: FSMContext,
    db: Database,
    scheduler: PostScheduler,
    channel_id: str,
):
    action = callback.data.split(":", 1)[1]
    data = await state.get_data()
    now = datetime.now()

    if action == "back":
        await state.set_state(NewPost.preview)
        await callback.message.edit_text("Проверьте объявление:", reply_markup=kb_preview())
        await callback.answer()
        return

    if action == "custom":
        await state.set_state(NewPost.custom_dt)
        await callback.message.edit_text(
            "📅 Введите дату и время публикации:\n"
            "<code>ДД.ММ.ГГГГ ЧЧ:ММ</code>\n\n"
            "Пример: <code>25.12.2024 14:30</code>"
        )
        await callback.answer()
        return

    times = {
        "now":      None,
        "1h":       now + timedelta(hours=1),
        "3h":       now + timedelta(hours=3),
        "tomorrow": (now + timedelta(days=1)).replace(hour=10, minute=0, second=0, microsecond=0),
    }
    scheduled_at = times.get(action)
    await _save_and_publish(callback, state, db, scheduler, data, scheduled_at)
    await callback.answer()


@router.message(NewPost.custom_dt)
async def custom_datetime(
    message: Message,
    state: FSMContext,
    db: Database,
    scheduler: PostScheduler,
    channel_id: str,
):
    text = message.text.strip()
    try:
        scheduled_at = datetime.strptime(text, "%d.%m.%Y %H:%M")
    except ValueError:
        await message.answer(
            "⚠️ Неверный формат. Введите так:\n"
            "<code>ДД.ММ.ГГГГ ЧЧ:ММ</code>"
        )
        return
    if scheduled_at <= datetime.now():
        await message.answer("⚠️ Укажите будущее время.")
        return
    data = await state.get_data()
    await _save_and_publish(message, state, db, scheduler, data, scheduled_at)


async def _save_and_publish(event, state, db, scheduler, data, scheduled_at):
    user_id = event.from_user.id
    is_admin = await db.is_admin(user_id)

    kit = data.get("kit", [])
    caption = build_caption(
        category  = data["category"],
        brand     = data["brand"],
        model     = data["model"],
        storage   = data.get("storage"),
        condition = data["condition"],
        kit       = kit,
        price     = data["price"],
        battery   = data.get("battery"),
        address   = data.get("address"),
    )

    status = "scheduled" if scheduled_at else "pending"
    post_id = await db.create_post(
        user_id      = user_id,
        category     = data["category"],
        brand        = data["brand"],
        model        = data["model"],
        storage      = data.get("storage"),
        condition    = data["condition"],
        kit          = ", ".join(kit),
        price        = data["price"],
        photos       = data["photos"],
        caption      = caption,
        status       = status,
        scheduled_at = scheduled_at,
    )

    send = event.message if hasattr(event, "message") else event

    if scheduled_at is None:
        await scheduler.publish_now(post_id)
        await state.clear()
        await send.answer(
            f"✅ <b>Объявление опубликовано!</b>\n\nПост #{post_id} опубликован в канале.",
            reply_markup=kb_main(is_admin)
        )
    else:
        await scheduler.schedule_post(post_id, scheduled_at)
        await state.clear()
        date_str = scheduled_at.strftime("%d.%m.%Y в %H:%M")
        await send.answer(
            f"✅ <b>Публикация запланирована!</b>\n\nПост #{post_id} будет опубликован {date_str}.",
            reply_markup=kb_main(is_admin)
        )
