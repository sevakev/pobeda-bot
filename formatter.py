"""
Формирование текста поста
"""

from catalog import CATEGORY_ICONS, CATEGORIES, CONDITIONS, CONDITION_LABELS


def build_caption(
    category: str,
    brand: str,
    model: str,
    storage: str | None,
    condition: str,
    kit: list | str,
    price: int,
    battery: int | None = None,
    address: str | None = None,
) -> str:
    icon = CATEGORY_ICONS.get(category, "🔌")
    cat_label = CATEGORIES.get(category, category)

    # Заголовок
    skip_brands = {"другой", "другой производитель", "other"}
    if brand.lower().strip() in skip_brands:
        name = model
    else:
        name = f"{brand} {model}"
    if storage and storage not in (None, "__skip__", "Без памяти"):
        name += f" {storage}"

    # Состояние
    if condition in CONDITION_LABELS:
        cond_str = CONDITION_LABELS[condition]
    else:
        cond_str = condition  # кастомное

    # Комплект
    if isinstance(kit, list):
        kit_str = ", ".join(kit) if kit else "не указано"
    else:
        kit_str = kit or "не указано"

    # Форматирование цены
    price_fmt = f"{price:,}".replace(",", " ")

    battery_line = f"🔋 <b>АКБ:</b> {battery}%" if battery is not None else None

    lines = [
        f"{icon} <b>{name}</b>",
        f"",
        f"📦 <b>Категория:</b> {cat_label.split(' ', 1)[-1]}",
        f"⭐ <b>Состояние:</b> {cond_str}",
    ]
    if battery_line:
        lines.append(battery_line)
    addr_line = f"📍 <b>Адрес:</b> {address}" if address else f"📍 <b>Ломбард «Победа»</b>"
    lines += [
        f"📋 <b>Комплект:</b> {kit_str}",
        f"",
        f"💰 <b>Цена: {price_fmt} ₽</b>",
        f"",
        addr_line,
    ]
    return "\n".join(lines)


def build_preview(data: dict) -> str:
    """Строит текст предпросмотра с пометкой [ПРЕДПРОСМОТР]"""
    kit = data.get("kit", [])
    caption = build_caption(
        category  = data["category"],
        brand     = data["brand"],
        model     = data["model"],
        storage   = data.get("storage"),
        condition = data["condition"],
        kit       = kit,
        price     = data["price"],
    )
    return f"<b>🔍 ПРЕДПРОСМОТР ОБЪЯВЛЕНИЯ</b>\n\n{caption}"


def short_post_info(post: dict, idx: int = None) -> str:
    icon = CATEGORY_ICONS.get(post["category"], "🔌")
    name = f"{post['brand']} {post['model']}"
    if post.get("storage") and post["storage"] != "__skip__":
        name += f" {post['storage']}"
    price_fmt = f"{post['price']:,}".replace(",", " ")
    prefix = f"{idx}. " if idx is not None else ""
    return f"{prefix}{icon} {name} — {price_fmt} ₽"
